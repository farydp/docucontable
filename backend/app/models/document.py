import uuid
from datetime import date, datetime

from sqlalchemy import DateTime, Date, Float, ForeignKey, Numeric, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship
from decimal import Decimal

from app.database import Base


class Document(Base):
    __tablename__ = "documents"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("companies.id"), nullable=False, index=True
    )
    third_party_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("third_parties.id"), nullable=True
    )
    tipo_documento: Mapped[str] = mapped_column(String, nullable=False)
    # factura_venta | factura_compra | vale | recibo_caja | tiquete_pos | nota_credito | nota_debito | otro
    numero_documento: Mapped[str | None] = mapped_column(String, nullable=True)
    prefijo: Mapped[str | None] = mapped_column(String, nullable=True)
    cufe: Mapped[str | None] = mapped_column(String, nullable=True)
    fecha_emision: Mapped[date | None] = mapped_column(Date, nullable=True)
    fecha_vencimiento: Mapped[date | None] = mapped_column(Date, nullable=True)
    image_path: Mapped[str] = mapped_column(String, nullable=False)
    raw_ocr_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    extracted_data: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    confianza_extraccion: Mapped[float | None] = mapped_column(Float, nullable=True)
    subtotal: Mapped[Decimal | None] = mapped_column(Numeric(18, 2), nullable=True)
    iva: Mapped[Decimal | None] = mapped_column(Numeric(18, 2), nullable=True)
    rete_fuente: Mapped[Decimal | None] = mapped_column(Numeric(18, 2), nullable=True)
    rete_ica: Mapped[Decimal | None] = mapped_column(Numeric(18, 2), nullable=True)
    rete_iva: Mapped[Decimal | None] = mapped_column(Numeric(18, 2), nullable=True)
    inc: Mapped[Decimal | None] = mapped_column(Numeric(18, 2), nullable=True)
    total: Mapped[Decimal | None] = mapped_column(Numeric(18, 2), nullable=True)
    moneda: Mapped[str] = mapped_column(String, default="COP")
    cuenta_puc_sugerida: Mapped[str | None] = mapped_column(String, nullable=True)
    cuenta_puc_confirmada: Mapped[str | None] = mapped_column(String, nullable=True)
    status: Mapped[str] = mapped_column(String, default="pending")
    # pending | extracted | reviewed | exported
    export_destination: Mapped[str | None] = mapped_column(String, nullable=True)  # sheets | siigo
    exported_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    notas: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    company: Mapped["Company"] = relationship("Company", back_populates="documents")  # noqa: F821
    third_party: Mapped["ThirdParty | None"] = relationship("ThirdParty", back_populates="documents")  # noqa: F821
    items: Mapped[list["DocumentItem"]] = relationship("DocumentItem", back_populates="document", cascade="all, delete-orphan")  # noqa: F821
    accounting_entries: Mapped[list["AccountingEntry"]] = relationship("AccountingEntry", back_populates="document")  # noqa: F821
