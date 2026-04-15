import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Company(Base):
    __tablename__ = "companies"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    owner_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    razon_social: Mapped[str] = mapped_column(String, nullable=False)
    nit: Mapped[str] = mapped_column(String, nullable=False)
    digito_verificacion: Mapped[str] = mapped_column(String(1), nullable=False)
    regimen_tributario: Mapped[str] = mapped_column(String, nullable=False)  # SIMPLE | ORDINARIO
    responsable_iva: Mapped[bool] = mapped_column(Boolean, default=False)
    direccion: Mapped[str | None] = mapped_column(String, nullable=True)
    ciudad: Mapped[str | None] = mapped_column(String, nullable=True)
    departamento: Mapped[str | None] = mapped_column(String, nullable=True)
    email_facturacion: Mapped[str | None] = mapped_column(String, nullable=True)
    codigo_ciiu: Mapped[str | None] = mapped_column(String, nullable=True)
    sheets_spreadsheet_id: Mapped[str | None] = mapped_column(String, nullable=True)
    siigo_company_id: Mapped[str | None] = mapped_column(String, nullable=True)  # TODO FASE 2: Siigo
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    owner: Mapped["User"] = relationship("User", back_populates="companies")  # noqa: F821
    third_parties: Mapped[list["ThirdParty"]] = relationship("ThirdParty", back_populates="company")  # noqa: F821
    documents: Mapped[list["Document"]] = relationship("Document", back_populates="company")  # noqa: F821
    puc_accounts: Mapped[list["PucAccount"]] = relationship("PucAccount", back_populates="company")  # noqa: F821
    accounting_entries: Mapped[list["AccountingEntry"]] = relationship("AccountingEntry", back_populates="company")  # noqa: F821
