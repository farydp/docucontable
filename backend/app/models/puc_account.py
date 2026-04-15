import uuid

from sqlalchemy import Boolean, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class PucAccount(Base):
    __tablename__ = "puc_accounts"
    __table_args__ = (
        UniqueConstraint("company_id", "codigo", name="uq_puc_account"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("companies.id"), nullable=False, index=True
    )
    codigo: Mapped[str] = mapped_column(String, nullable=False, index=True)
    nombre: Mapped[str] = mapped_column(String, nullable=False)
    clase: Mapped[int] = mapped_column(Integer, nullable=False)      # 1-9
    naturaleza: Mapped[str] = mapped_column(String, nullable=False)  # debito | credito
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    company: Mapped["Company"] = relationship("Company", back_populates="puc_accounts")  # noqa: F821
