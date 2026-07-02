"""Benchmark SQL.

Medians are computed in Postgres with percentile_cont so nothing is baked
in at build time -- upload a new invoice and every stat shifts immediately.
"""

from sqlalchemy import text
from sqlalchemy.orm import Session

GROUP_STATS_SQL = """
WITH filtered AS (
    SELECT li.*, i.source_file, i.vehicle
    FROM line_items li
    JOIN invoices i ON i.id = li.invoice_id
    WHERE (:vehicle = '' OR i.vehicle = :vehicle)
      AND (:source = '' OR i.source_file = :source)
      AND (
        :search = ''
        OR li.description ILIKE '%%' || :search || '%%'
        OR COALESCE(li.part_no, '') ILIKE '%%' || :search || '%%'
        OR COALESCE(i.vehicle, '') ILIKE '%%' || :search || '%%'
      )
)
SELECT
    group_key,
    mode() WITHIN GROUP (ORDER BY description)                    AS label,
    count(*)                                                      AS count,
    percentile_cont(0.5) WITHIN GROUP (ORDER BY price)::float     AS median,
    min(price)::float                                             AS min,
    max(price)::float                                             AS max,
    array_agg(price::float ORDER BY price)                        AS prices
FROM filtered
GROUP BY group_key
"""

EXACT_STATS_CTE = """
exact_stats AS (
    SELECT
        exact_key,
        count(*)                                                  AS exact_count,
        percentile_cont(0.5) WITHIN GROUP (ORDER BY price)::float AS exact_median
    FROM line_items
    GROUP BY exact_key
)
"""

ITEMS_SQL = f"""
WITH {EXACT_STATS_CTE}
SELECT
    li.id, li.description, li.part_no, li.price::float AS price,
    li.group_key, li.exact_key,
    i.source_file AS source, i.supplier, i.invoice_no AS invoice,
    i.invoice_date AS date, i.vehicle, i.chassis,
    es.exact_count, es.exact_median
FROM line_items li
JOIN invoices i ON i.id = li.invoice_id
JOIN exact_stats es ON es.exact_key = li.exact_key
WHERE (:search = ''
       OR li.description ILIKE '%%' || :search || '%%'
       OR COALESCE(li.part_no, '') ILIKE '%%' || :search || '%%'
       OR COALESCE(i.vehicle, '') ILIKE '%%' || :search || '%%'
       OR i.source_file ILIKE '%%' || :search || '%%')
  AND (:group_key = '' OR li.group_key = :group_key)
ORDER BY li.description, li.price
"""

PEERS_SQL = """
SELECT li.id, li.exact_key, li.price::float AS price,
       i.source_file AS source, i.invoice_no AS invoice, i.vehicle
FROM line_items li
JOIN invoices i ON i.id = li.invoice_id
WHERE li.exact_key = ANY(:keys)
"""


def fetch_group_stats(db: Session, search="", vehicle="", source=""):
    return db.execute(
        text(GROUP_STATS_SQL),
        {"search": search, "vehicle": vehicle, "source": source},
    ).mappings().all()


def fetch_items(db: Session, search="", group_key=""):
    return db.execute(
        text(ITEMS_SQL), {"search": search, "group_key": group_key}
    ).mappings().all()


def fetch_peers(db: Session, exact_keys: list[str]):
    if not exact_keys:
        return []
    return db.execute(text(PEERS_SQL), {"keys": exact_keys}).mappings().all()
