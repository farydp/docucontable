import uuid
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import Date, DateTime, ForeignKey, Numeric, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class AccountingEntry(Base):
    __tablename__ = "accounting_entries"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    document_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("documents.id"), nullable=False, index=True
    )
    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("companies.id"), nullable=False
    )
    numero_comprobante: Mapped[str | None] = mapped_column(String, nullable=True)
    fecha: Mapped[date] = mapped_column(Date, nullable=False)
    descripcion: Mapped[str | None] = mapped_column(String, nullable=True)
    created_by: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    document: Mapped["Document"] = relationship("Document", back_populates="accounting_entries")  # noqa: F821
    company: Mapped["Company"] = relationship("Company", back_populates="accounting_entries")  # noqa: F821
    lines: Mapped[list["AccountingEntryLine"]] = relationship(
        "AccountingEntryLine", back_populates="entry", cascade="all, delete-orphan"
    )


class AccountingEntryLine(Base):
    __tablename__ = "accounting_entry_lines"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    entry_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("accounting_entries.id"), nullable=False, index=True
    )
    cuenta_puc: Mapped[str] = mapped_column(String, nullable=False)
    tercero_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("third_parties.id"), nullable=True
    )
    naturaleza: Mapped[str] = mapped_column(String, nullable=False)  # debito | credito
    valor: Mapped[Decimal] = mapped_column(Numeric(18, 2), nullable=False)
    concepto: Mapped[str | None] = mapped_column(String, nullable=True)

    entry: Mapped["AccountingEntry"] = relationship("AccountingEntry", back_populates="lines")
