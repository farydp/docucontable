"""
FASE 2 - Integración Siigo
Documentación API: https://developer.siigo.com/
Endpoints necesarios:
  POST /v1/documents - crear documento
  POST /v1/journals  - crear comprobante contable
Autenticación: OAuth2 con client_id y client_secret

Para implementar en Fase 2:
1. Obtener token OAuth2 con client_id y client_secret
2. Mapear tipos de documentos DocuContable → tipos Siigo
3. Mapear cuentas PUC a centros de costo Siigo
4. Crear documento con sus ítems
5. Opcionalmente crear comprobante contable asociado
"""

# TODO FASE 2: Importar httpx y configurar cliente OAuth2
# import httpx
# from app.config import get_settings


async def export_to_siigo(document_id: str) -> dict:
    """
    TODO FASE 2: Exportar documento a Siigo.
    Ver comentarios al inicio de este archivo para la guía de implementación.
    """
    raise NotImplementedError(
        "Integración Siigo pendiente de implementación en Fase 2. "
        "Ver comentarios en app/services/siigo_service.py para los pasos de implementación."
    )


async def get_siigo_token(client_id: str, client_secret: str) -> str:
    """
    TODO FASE 2: Obtener token OAuth2 de Siigo.
    POST https://api.siigo.com/auth/v1/token
    Body: {"grant_type": "client_credentials", "client_id": ..., "client_secret": ...}
    """
    raise NotImplementedError("Autenticación Siigo pendiente. Ver TODO FASE 2.")
