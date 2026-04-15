import uuid
from datetime import datetime

from pydantic import BaseModel, EmailStr


class CompanyCreate(BaseModel):
    razon_social: str
    nit: str
    digito_verificacion: str
    regimen_tributario: str  # SIMPLE | ORDINARIO
    responsable_iva: bool = False
    direccion: str | None = None
    ciudad: str | None = None
    departamento: str | None = None
    email_facturacion: EmailStr | None = None
    codigo_ciiu: str | None = None


class CompanyUpdate(BaseModel):
    razon_social: str | None = None
    regimen_tributario: str | None = None
    responsable_iva: bool | None = None
    direccion: str | None = None
    ciudad: str | None = None
    departamento: str | None = None
    email_facturacion: str | None = None
    codigo_ciiu: str | None = None
    sheets_spreadsheet_id: str | None = None


class CompanyResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: uuid.UUID
    owner_id: uuid.UUID
    razon_social: str
    nit: str
    digito_verificacion: str
    regimen_tributario: str
    responsable_iva: bool
    direccion: str | None
    ciudad: str | None
    departamento: str | None
    email_facturacion: str | None
    codigo_ciiu: str | None
    sheets_spreadsheet_id: str | None
    created_at: datetime


class ThirdPartyCreate(BaseModel):
    tipo: str  # proveedor | cliente | ambos
    tipo_persona: str  # natural | juridica
    razon_social: str
    tipo_documento: str  # NIT | CC | CE | PASAPORTE
    numero_documento: str
    digito_verificacion: str | None = None
    direccion: str | None = None
    ciudad: str | None = None
    telefono: str | None = None
    email: str | None = None
    cuenta_puc_default: str | None = None


class ThirdPartyUpdate(BaseModel):
    tipo: str | None = None
    tipo_persona: str | None = None
    razon_social: str | None = None
    direccion: str | None = None
    ciudad: str | None = None
    telefono: str | None = None
    email: str | None = None
    cuenta_puc_default: str | None = None


class ThirdPartyResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: uuid.UUID
    company_id: uuid.UUID
    tipo: str
    tipo_persona: str
    razon_social: str
    tipo_documento: str
    numero_documento: str
    digito_verificacion: str | None
    direccion: str | None
    ciudad: str | None
    telefono: str | None
    email: str | None
    cuenta_puc_default: str | None
    created_at: datetime


class PucAccountResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: uuid.UUID
    codigo: str
    nombre: str
    clase: int
    naturaleza: str
    is_active: bool
