from pydantic import BaseModel


class ExtractedProveedor(BaseModel):
    razon_social: str | None = None
    tipo_documento: str | None = None
    numero_documento: str | None = None
    digito_verificacion: str | None = None
    direccion: str | None = None
    ciudad: str | None = None
    telefono: str | None = None
    email: str | None = None


class ExtractedCliente(BaseModel):
    razon_social: str | None = None
    tipo_documento: str | None = None
    numero_documento: str | None = None


class ExtractedItem(BaseModel):
    descripcion: str
    codigo_producto: str | None = None
    unidad_medida: str | None = None
    cantidad: float = 1
    precio_unitario: float = 0.0
    descuento: float = 0.0
    subtotal: float = 0.0
    tarifa_iva: int = 19
    valor_iva: float = 0.0
    cuenta_puc_sugerida: str | None = None


class ExtractionResult(BaseModel):
    tipo_documento: str
    numero_documento: str | None = None
    prefijo: str | None = None
    cufe: str | None = None
    fecha_emision: str | None = None  # YYYY-MM-DD
    fecha_vencimiento: str | None = None  # YYYY-MM-DD
    proveedor: ExtractedProveedor = ExtractedProveedor()
    cliente: ExtractedCliente = ExtractedCliente()
    items: list[ExtractedItem] = []
    subtotal: float = 0.0
    iva: float = 0.0
    rete_fuente: float = 0.0
    rete_ica: float = 0.0
    rete_iva: float = 0.0
    inc: float = 0.0
    total: float = 0.0
    moneda: str = "COP"
    cuenta_puc_sugerida: str = ""
    categoria_contable: str = ""
    confianza: float = 0.5
