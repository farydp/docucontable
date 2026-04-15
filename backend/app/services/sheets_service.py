import logging
from datetime import datetime

import gspread

from app.config import get_google_credentials
from app.models.document import Document

logger = logging.getLogger(__name__)

SHEETS_SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]

DOCUMENTOS_HEADERS = [
    "ID", "Fecha", "Tipo", "Número", "Proveedor/Cliente", "NIT",
    "Subtotal", "IVA", "ReteFuente", "ReteICA", "Total",
    "Cuenta PUC", "Estado",
]

ITEMS_HEADERS = [
    "DocumentoID", "Descripción", "CódigoProducto", "Unidad",
    "Cantidad", "PrecioUnitario", "Descuento", "Subtotal",
    "TarifaIVA", "ValorIVA", "CuentaPUC",
]


def _get_or_create_worksheet(spreadsheet: gspread.Spreadsheet, title: str, headers: list[str]):
    """Obtiene una hoja o la crea con encabezados si no existe."""
    try:
        ws = spreadsheet.worksheet(title)
    except gspread.WorksheetNotFound:
        ws = spreadsheet.add_worksheet(title=title, rows=1000, cols=len(headers))
        ws.append_row(headers)
    return ws


async def export_document(document: Document, spreadsheet_id: str) -> str:
    """
    Exporta un documento y sus ítems a Google Sheets.
    Retorna el URL del spreadsheet.
    """
    try:
        credentials = get_google_credentials(scopes=SHEETS_SCOPES)
        gc = gspread.authorize(credentials)
        spreadsheet = gc.open_by_key(spreadsheet_id)
    except Exception as e:
        raise RuntimeError(
            f"No se pudo conectar al spreadsheet '{spreadsheet_id}'. "
            f"Verifique que el ID sea correcto y que la cuenta de servicio tenga acceso. Error: {e}"
        ) from e

    # Hoja Documentos
    ws_docs = _get_or_create_worksheet(spreadsheet, "Documentos", DOCUMENTOS_HEADERS)
    proveedor_nombre = ""
    proveedor_nit = ""
    if document.third_party:
        proveedor_nombre = document.third_party.razon_social
        proveedor_nit = document.third_party.numero_documento

    doc_row = [
        str(document.id),
        document.fecha_emision.isoformat() if document.fecha_emision else "",
        document.tipo_documento,
        document.numero_documento or "",
        proveedor_nombre,
        proveedor_nit,
        float(document.subtotal or 0),
        float(document.iva or 0),
        float(document.rete_fuente or 0),
        float(document.rete_ica or 0),
        float(document.total or 0),
        document.cuenta_puc_confirmada or document.cuenta_puc_sugerida or "",
        document.status,
    ]
    ws_docs.append_row(doc_row)

    # Hoja Items
    if document.items:
        ws_items = _get_or_create_worksheet(spreadsheet, "Items", ITEMS_HEADERS)
        item_rows = []
        for item in document.items:
            item_rows.append([
                str(document.id),
                item.descripcion,
                item.codigo_producto or "",
                item.unidad_medida or "",
                float(item.cantidad),
                float(item.precio_unitario),
                float(item.descuento),
                float(item.subtotal),
                item.tarifa_iva,
                float(item.valor_iva),
                item.cuenta_puc or "",
            ])
        ws_items.append_rows(item_rows)

    spreadsheet_url = f"https://docs.google.com/spreadsheets/d/{spreadsheet_id}"
    logger.info(f"Documento {document.id} exportado a Sheets: {spreadsheet_url}")
    return spreadsheet_url
