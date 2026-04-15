import uuid
from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel


class DocumentItemResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: uuid.UUID
    descripcion: str
    codigo_producto: str | None
    unidad_medida: str | None
    cantidad: Decimal
    precio_unitario: Decimal
    descuento: Decimal
    subtotal: Decimal
    tarifa_iva: int
    valor_iva: Decimal
    cuenta_puc: str | None
    orden: int


class DocumentItemUpdate(BaseModel):
    descripcion: str | None = None
    codigo_producto: str | None = None
    unidad_medida: str | None = None
    cantidad: Decimal | None = None
    precio_unitario: Decimal | None = None
    descuento: Decimal | None = None
    subtotal: Decimal | None = None
    tarifa_iva: int | None = None
    valor_iva: Decimal | None = None
    cuenta_puc: str | None = None
    orden: int | None = None


class DocumentResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: uuid.UUID
    company_id: uuid.UUID
    third_party_id: uuid.UUID | None
    tipo_documento: str
    numero_documento: str | None
    prefijo: str | None
    cufe: str | None
    fecha_emision: date | None
    fecha_vencimiento: date | None
    image_path: str
    raw_ocr_text: str | None
    extracted_data: dict | None
    confianza_extraccion: float | None
    subtotal: Decimal | None
    iva: Decimal | None
    rete_fuente: Decimal | None
    rete_ica: Decimal | None
    rete_iva: Decimal | None
    inc: Decimal | None
    total: Decimal | None
    moneda: str
    cuenta_puc_sugerida: str | None
    cuenta_puc_confirmada: str | None
    status: str
    export_destination: str | None
    exported_at: datetime | None
    notas: str | None
    created_at: datetime
    updated_at: datetime
    items: list[DocumentItemResponse] = []


class DocumentUpdate(BaseModel):
    tipo_documento: str | None = None
    numero_documento: str | None = None
    prefijo: str | None = None
    cufe: str | None = None
    fecha_emision: date | None = None
    fecha_vencimiento: date | None = None
    subtotal: Decimal | None = None
    iva: Decimal | None = None
    rete_fuente: Decimal | None = None
    rete_ica: Decimal | None = None
    rete_iva: Decimal | None = None
    inc: Decimal | None = None
    total: Decimal | None = None
    cuenta_puc_confirmada: str | None = None
    notas: str | None = None
    third_party_id: uuid.UUID | None = None
    items: list[DocumentItemUpdate] | None = None
