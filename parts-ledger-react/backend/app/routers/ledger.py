from collections import defaultdict

from fastapi import APIRouter, Depends, Query
from sqlalchemy import distinct, func, text
from sqlalchemy.orm import Session

from ..auth import get_current_user
from ..database import get_db
from ..grouping import flag_for
from ..models import Invoice, LineItem
from ..queries import fetch_group_stats, fetch_items, fetch_peers
from ..schemas import GroupOut, ItemOut, PeerOut, StatsOut

router = APIRouter(
    prefix="/api", tags=["ledger"], dependencies=[Depends(get_current_user)]
)


def _build_items(db: Session, rows, with_peers: bool = False) -> list[ItemOut]:
    peers_by_key: dict[str, list] = defaultdict(list)
    if with_peers:
        keys = list({r["exact_key"] for r in rows})
        for p in fetch_peers(db, keys):
            peers_by_key[p["exact_key"]].append(p)

    items: list[ItemOut] = []
    for r in rows:
        exact_median = r["exact_median"]
        exact_count = r["exact_count"]
        exact_flag = flag_for(r["price"], exact_median, exact_count)
        exact_ratio = (
            round(r["price"] / exact_median, 3)
            if exact_median and exact_count >= 2
            else None
        )
        peers = [
            PeerOut(price=p["price"], source=p["source"], invoice=p["invoice"], vehicle=p["vehicle"])
            for p in peers_by_key.get(r["exact_key"], [])
            if p["id"] != r["id"]
        ]
        items.append(
            ItemOut(
                id=r["id"],
                description=r["description"],
                part_no=r["part_no"],
                price=r["price"],
                source=r["source"],
                supplier=r["supplier"],
                invoice=r["invoice"],
                date=r["date"],
                vehicle=r["vehicle"],
                chassis=r["chassis"],
                group_key=r["group_key"],
                exact_key=r["exact_key"],
                exact_count=exact_count,
                exact_median=exact_median if exact_count >= 2 else None,
                exact_ratio=exact_ratio,
                exact_flag=exact_flag,
                exact_peers=peers,
            )
        )
    return items


@router.get("/stats", response_model=StatsOut)
def stats(db: Session = Depends(get_db)):
    total_items = db.query(func.count(LineItem.id)).scalar() or 0
    total_groups = db.query(func.count(distinct(LineItem.group_key))).scalar() or 0

    group_rows = fetch_group_stats(db)
    comparable = sum(1 for g in group_rows if g["count"] >= 2)

    overall_median = None
    if total_items:
        overall_median = db.execute(
            text(
                "SELECT percentile_cont(0.5) WITHIN GROUP (ORDER BY price)::float "
                "FROM line_items"
            )
        ).scalar()

    item_rows = fetch_items(db)
    exact_counts: dict[str, int] = {}
    for r in item_rows:
        exact_counts[r["exact_key"]] = r["exact_count"]
    exact_comparable = sum(1 for c in exact_counts.values() if c >= 2)

    high = low = 0
    for r in item_rows:
        f = flag_for(r["price"], r["exact_median"], r["exact_count"])
        if f == "high":
            high += 1
        elif f == "low":
            low += 1

    vehicles = [
        v for (v,) in db.query(distinct(Invoice.vehicle)).order_by(Invoice.vehicle) if v
    ]
    sources = [
        s
        for (s,) in db.query(distinct(Invoice.source_file)).order_by(Invoice.source_file)
        if s
    ]
    return StatsOut(
        total_items=total_items,
        total_groups=total_groups,
        comparable_groups=comparable,
        overall_median=float(overall_median) if overall_median is not None else None,
        exact_comparable_groups=exact_comparable,
        exact_high_flags=high,
        exact_low_flags=low,
        vehicles=vehicles,
        sources=sources,
    )


@router.get("/groups", response_model=list[GroupOut])
def groups(
    db: Session = Depends(get_db),
    search: str = "",
    vehicle: str = "",
    source: str = "",
    comparable_only: bool = False,
    sort: str = Query("count", pattern="^(count|medianDesc|medianAsc|az)$"),
):
    rows = fetch_group_stats(db, search=search, vehicle=vehicle, source=source)
    out = [GroupOut(**dict(r)) for r in rows]
    if comparable_only:
        out = [g for g in out if g.count >= 2]
    if sort == "count":
        out.sort(key=lambda g: (-g.count, g.label))
    elif sort == "medianDesc":
        out.sort(key=lambda g: -(g.median or 0))
    elif sort == "medianAsc":
        out.sort(key=lambda g: g.median or 0)
    else:
        out.sort(key=lambda g: g.label)
    return out


@router.get("/groups/{group_key}/items", response_model=list[ItemOut])
def group_items(group_key: str, db: Session = Depends(get_db)):
    rows = fetch_items(db, group_key=group_key)
    items = _build_items(db, rows, with_peers=True)
    prices = sorted(i.price for i in items)
    median = None
    if prices:
        mid = len(prices) // 2
        median = (
            prices[mid]
            if len(prices) % 2
            else (prices[mid - 1] + prices[mid]) / 2
        )
    for i in items:
        i.group_median = median
        if median:
            i.group_ratio = round(i.price / median, 3)
            i.group_flag = flag_for(i.price, median, len(items))
    return items


@router.get("/items", response_model=list[ItemOut])
def items(db: Session = Depends(get_db), search: str = ""):
    rows = fetch_items(db, search=search)
    return _build_items(db, rows)


@router.get("/items/flagged", response_model=list[ItemOut])
def flagged(db: Session = Depends(get_db), direction: str = Query("high", pattern="^(high|low|both)$")):
    rows = fetch_items(db)
    items = _build_items(db, rows, with_peers=True)
    wanted = {"high", "low"} if direction == "both" else {direction}
    return [i for i in items if i.exact_flag in wanted]
