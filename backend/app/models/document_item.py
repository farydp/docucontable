import uuid
from decimal import Decimal

from sqlalchemy import ForeignKey, Integer, Numeric, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class DocumentItem(Base):
    __tablename__ = "document_items"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    document_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("documents.id"), nullable=False, index=True
    )
    descripcion: Mapped[str] = mapped_column(String, nullable=False)
    codigo_producto: Mapped[str | None] = mapped_column(String, nullable=True)
    unidad_medida: Mapped[str | None] = mapped_column(String, nullable=True)
    cantidad: Mapped[Decimal] = mapped_column(Numeric(18, 4), default=1)
    precio_unitario: Mapped[Decimal] = mapped_column(Numeric(18, 2), nullable=False)
    descuento: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=0)
    subtotal: Mapped[Decimal] = mapped_column(Numeric(18, 2), nullable=False)
    tarifa_iva: Mapped[int] = mapped_column(Integer, default=19)  # 0 | 5 | 19
    valor_iva: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=0)
    cuenta_puc: Mapped[str | None] = mapped_column(String, nullable=True)
    orden: Mapped[int] = mapped_column(Integer, default=0)

    document: Mapped["Document"] = relationship("Document", back_populates="items")  # noqa: F821
