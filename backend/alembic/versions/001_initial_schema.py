"""Initial schema

Revision ID: 001
Revises:
Create Date: 2026-04-14
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("email", sa.String(), nullable=False),
        sa.Column("hashed_password", sa.String(), nullable=False),
        sa.Column("full_name", sa.String(), nullable=False),
        sa.Column("numero_tarjeta_profesional", sa.String(), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default="true"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("email"),
    )
    op.create_index("ix_users_email", "users", ["email"])

    op.create_table(
        "companies",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("owner_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("razon_social", sa.String(), nullable=False),
        sa.Column("nit", sa.String(), nullable=False),
        sa.Column("digito_verificacion", sa.String(1), nullable=False),
        sa.Column("regimen_tributario", sa.String(), nullable=False),
        sa.Column("responsable_iva", sa.Boolean(), nullable=False, server_default="false"),
        sa.Column("direccion", sa.String(), nullable=True),
        sa.Column("ciudad", sa.String(), nullable=True),
        sa.Column("departamento", sa.String(), nullable=True),
        sa.Column("email_facturacion", sa.String(), nullable=True),
        sa.Column("codigo_ciiu", sa.String(), nullable=True),
        sa.Column("sheets_spreadsheet_id", sa.String(), nullable=True),
        sa.Column("siigo_company_id", sa.String(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["owner_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "puc_accounts",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("company_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("codigo", sa.String(), nullable=False),
        sa.Column("nombre", sa.String(), nullable=False),
        sa.Column("clase", sa.Integer(), nullable=False),
        sa.Column("naturaleza", sa.String(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default="true"),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("company_id", "codigo", name="uq_puc_account"),
    )
    op.create_index("ix_puc_accounts_company_id", "puc_accounts", ["company_id"])
    op.create_index("ix_puc_accounts_codigo", "puc_accounts", ["codigo"])

    op.create_table(
        "third_parties",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("company_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("tipo", sa.String(), nullable=False),
        sa.Column("tipo_persona", sa.String(), nullable=False),
        sa.Column("razon_social", sa.String(), nullable=False),
        sa.Column("tipo_documento", sa.String(), nullable=False),
        sa.Column("numero_documento", sa.String(), nullable=False),
        sa.Column("digito_verificacion", sa.String(1), nullable=True),
        sa.Column("direccion", sa.String(), nullable=True),
        sa.Column("ciudad", sa.String(), nullable=True),
        sa.Column("telefono", sa.String(), nullable=True),
        sa.Column("email", sa.String(), nullable=True),
        sa.Column("cuenta_puc_default", sa.String(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("company_id", "tipo_documento", "numero_documento", name="uq_third_party"),
    )
    op.create_index("ix_third_parties_company_id", "third_parties", ["company_id"])

    op.create_table(
        "documents",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("company_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("third_party_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("tipo_documento", sa.String(), nullable=False),
        sa.Column("numero_documento", sa.String(), nullable=True),
        sa.Column("prefijo", sa.String(), nullable=True),
        sa.Column("cufe", sa.String(), nullable=True),
        sa.Column("fecha_emision", sa.Date(), nullable=True),
        sa.Column("fecha_vencimiento", sa.Date(), nullable=True),
        sa.Column("image_path", sa.String(), nullable=False),
        sa.Column("raw_ocr_text", sa.Text(), nullable=True),
        sa.Column("extracted_data", postgresql.JSONB(), nullable=True),
        sa.Column("confianza_extraccion", sa.Float(), nullable=True),
        sa.Column("subtotal", sa.Numeric(18, 2), nullable=True),
        sa.Column("iva", sa.Numeric(18, 2), nullable=True),
        sa.Column("rete_fuente", sa.Numeric(18, 2), nullable=True),
        sa.Column("rete_ica", sa.Numeric(18, 2), nullable=True),
        sa.Column("rete_iva", sa.Numeric(18, 2), nullable=True),
        sa.Column("inc", sa.Numeric(18, 2), nullable=True),
        sa.Column("total", sa.Numeric(18, 2), nullable=True),
        sa.Column("moneda", sa.String(), nullable=False, server_default="COP"),
        sa.Column("cuenta_puc_sugerida", sa.String(), nullable=True),
        sa.Column("cuenta_puc_confirmada", sa.String(), nullable=True),
        sa.Column("status", sa.String(), nullable=False, server_default="pending"),
        sa.Column("export_destination", sa.String(), nullable=True),
        sa.Column("exported_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("notas", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"]),
        sa.ForeignKeyConstraint(["third_party_id"], ["third_parties.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_documents_company_id", "documents", ["company_id"])

    op.create_table(
        "document_items",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("document_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("descripcion", sa.String(), nullable=False),
        sa.Column("codigo_producto", sa.String(), nullable=True),
        sa.Column("unidad_medida", sa.String(), nullable=True),
        sa.Column("cantidad", sa.Numeric(18, 4), nullable=False, server_default="1"),
        sa.Column("precio_unitario", sa.Numeric(18, 2), nullable=False),
        sa.Column("descuento", sa.Numeric(18, 2), nullable=False, server_default="0"),
        sa.Column("subtotal", sa.Numeric(18, 2), nullable=False),
        sa.Column("tarifa_iva", sa.Integer(), nullable=False, server_default="19"),
        sa.Column("valor_iva", sa.Numeric(18, 2), nullable=False, server_default="0"),
        sa.Column("cuenta_puc", sa.String(), nullable=True),
        sa.Column("orden", sa.Integer(), nullable=False, server_default="0"),
        sa.ForeignKeyConstraint(["document_id"], ["documents.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_document_items_document_id", "document_items", ["document_id"])

    op.create_table(
        "accounting_entries",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("document_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("company_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("numero_comprobante", sa.String(), nullable=True),
        sa.Column("fecha", sa.Date(), nullable=False),
        sa.Column("descripcion", sa.String(), nullable=True),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"]),
        sa.ForeignKeyConstraint(["document_id"], ["documents.id"]),
        sa.ForeignKeyConstraint(["created_by"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "accounting_entry_lines",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("entry_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("cuenta_puc", sa.String(), nullable=False),
        sa.Column("tercero_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("naturaleza", sa.String(), nullable=False),
        sa.Column("valor", sa.Numeric(18, 2), nullable=False),
        sa.Column("concepto", sa.String(), nullable=True),
        sa.ForeignKeyConstraint(["entry_id"], ["accounting_entries.id"]),
        sa.ForeignKeyConstraint(["tercero_id"], ["third_parties.id"]),
        sa.PrimaryKeyConstraint("id"),
    )


def downgrade() -> None:
    op.drop_table("accounting_entry_lines")
    op.drop_table("accounting_entries")
    op.drop_table("document_items")
    op.drop_table("documents")
    op.drop_table("third_parties")
    op.drop_table("puc_accounts")
    op.drop_table("companies")
    op.drop_table("users")
