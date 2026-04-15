import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class ThirdParty(Base):
    __tablename__ = "third_parties"
    __table_args__ = (
        UniqueConstraint("company_id", "tipo_documento", "numero_documento", name="uq_third_party"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("companies.id"), nullable=False, index=True
    )
    tipo: Mapped[str] = mapped_column(String, nullable=False)         # proveedor | cliente | ambos
    tipo_persona: Mapped[str] = mapped_column(String, nullable=False) # natural | juridica
    razon_social: Mapped[str] = mapped_column(String, nullable=False)
    tipo_documento: Mapped[str] = mapped_column(String, nullable=False)  # NIT | CC | CE | PASAPORTE
    numero_documento: Mapped[str] = mapped_column(String, nullable=False)
    digito_verificacion: Mapped[str | None] = mapped_column(String(1), nullable=True)
    direccion: Mapped[str | None] = mapped_column(String, nullable=True)
    ciudad: Mapped[str | None] = mapped_column(String, nullable=True)
    telefono: Mapped[str | None] = mapped_column(String, nullable=True)
    email: Mapped[str | None] = mapped_column(String, nullable=True)
    cuenta_puc_default: Mapped[str | None] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    company: Mapped["Company"] = relationship("Company", back_populates="third_parties")  # noqa: F821
    documents: Mapped[list["Document"]] = relationship("Document", back_populates="third_party")  # noqa: F821
