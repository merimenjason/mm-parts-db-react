from datetime import datetime

from sqlalchemy import JSON, DateTime, ForeignKey, Index, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255))


class Invoice(Base):
    __tablename__ = "invoices"

    id: Mapped[int] = mapped_column(primary_key=True)
    source_file: Mapped[str] = mapped_column(String(255), index=True)
    supplier: Mapped[str | None] = mapped_column(String(255))
    invoice_no: Mapped[str | None] = mapped_column(String(255))
    invoice_date: Mapped[str | None] = mapped_column(String(64))  # source formats vary
    vehicle: Mapped[str | None] = mapped_column(String(255), index=True)
    chassis: Mapped[str | None] = mapped_column(String(255))

    items: Mapped[list["LineItem"]] = relationship(
        back_populates="invoice", cascade="all, delete-orphan"
    )


class LineItem(Base):
    __tablename__ = "line_items"

    id: Mapped[int] = mapped_column(primary_key=True)
    invoice_id: Mapped[int] = mapped_column(ForeignKey("invoices.id"), index=True)
    description: Mapped[str] = mapped_column(Text)
    part_no: Mapped[str | None] = mapped_column(String(255))
    price: Mapped[float] = mapped_column(Numeric(12, 2))
    group_key: Mapped[str] = mapped_column(String(512), index=True)
    exact_key: Mapped[str] = mapped_column(String(512), index=True)

    invoice: Mapped[Invoice] = relationship(back_populates="items")


Index("ix_line_items_group_exact", LineItem.group_key, LineItem.exact_key)


class IngestJob(Base):
    __tablename__ = "ingest_jobs"

    id: Mapped[int] = mapped_column(primary_key=True)
    filename: Mapped[str] = mapped_column(String(255))
    stored_path: Mapped[str] = mapped_column(String(512))
    status: Mapped[str] = mapped_column(String(32), default="uploaded")
    # uploaded -> parsed (needs review) -> confirmed | failed
    error: Mapped[str | None] = mapped_column(Text)
    header: Mapped[dict | None] = mapped_column(JSON)   # guessed invoice header
    rows: Mapped[list | None] = mapped_column(JSON)     # extracted line items
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
