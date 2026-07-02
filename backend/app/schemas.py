from pydantic import BaseModel


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserOut(BaseModel):
    id: int
    email: str

    class Config:
        from_attributes = True


class StatsOut(BaseModel):
    total_items: int
    total_groups: int
    comparable_groups: int
    overall_median: float | None
    exact_comparable_groups: int
    exact_high_flags: int
    exact_low_flags: int
    vehicles: list[str]
    sources: list[str]


class GroupOut(BaseModel):
    group_key: str
    label: str
    count: int
    median: float | None
    min: float | None
    max: float | None
    prices: list[float]


class PeerOut(BaseModel):
    price: float
    source: str
    invoice: str | None
    vehicle: str | None


class ItemOut(BaseModel):
    id: int
    description: str
    part_no: str | None
    price: float
    source: str
    supplier: str | None
    invoice: str | None
    date: str | None
    vehicle: str | None
    chassis: str | None
    group_key: str
    exact_key: str
    # fuzzy-group comparison (browse tab)
    group_median: float | None = None
    group_ratio: float | None = None
    group_flag: str = "none"
    # strict exact-match comparison (flagged / all tabs)
    exact_count: int = 1
    exact_median: float | None = None
    exact_ratio: float | None = None
    exact_flag: str = "none"
    exact_peers: list[PeerOut] = []


class IngestRowIn(BaseModel):
    description: str
    part_no: str | None = None
    price: float


class IngestConfirmIn(BaseModel):
    source_file: str
    supplier: str | None = None
    invoice_no: str | None = None
    invoice_date: str | None = None
    vehicle: str | None = None
    chassis: str | None = None
    rows: list[IngestRowIn]


class IngestJobOut(BaseModel):
    id: int
    filename: str
    status: str
    error: str | None
    header: dict | None
    rows: list | None
    created_at: str

    class Config:
        from_attributes = True
