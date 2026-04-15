import logging
from functools import lru_cache

from app.config import get_settings

logger = logging.getLogger(__name__)

VISION_SCOPES = ["https://www.googleapis.com/auth/cloud-vision"]


@lru_cache(maxsize=1)
def _get_vision_client():
    """Inicializa el cliente de Google Vision. Se cachea para reutilizar la conexión."""
    try:
        from google.cloud import vision
        from app.config import get_google_credentials

        credentials = get_google_credentials(scopes=VISION_SCOPES)
        client = vision.ImageAnnotatorClient(credentials=credentials)
        return client
    except Exception as e:
        logger.error(
            "Error al inicializar Google Vision API. "
            "Verifique que GOOGLE_APPLICATION_CREDENTIALS o GOOGLE_CREDENTIALS_JSON estén configurados. "
            f"Detalle: {e}"
        )
        raise RuntimeError(
            "No se pudo conectar con Google Vision API. "
            "Configure las credenciales correctamente antes de procesar imágenes."
        ) from e


async def extract_text(image_bytes: bytes, max_retries: int = 2) -> dict:
    """
    Extrae texto de una imagen usando Google Cloud Vision DOCUMENT_TEXT_DETECTION.
    Retorna {'full_text': str, 'blocks': list}.
    Reintenta hasta max_retries veces en caso de error.
    """
    from google.cloud import vision

    last_error = None
    for attempt in range(max_retries + 1):
        try:
            client = _get_vision_client()
            image = vision.Image(content=image_bytes)
            response = client.document_text_detection(image=image)

            if response.error.message:
                raise RuntimeError(
                    f"Google Vision retornó un error: {response.error.message}"
                )

            full_text = response.full_text_annotation.text if response.full_text_annotation else ""

            blocks = []
            for page in response.full_text_annotation.pages:
                for block in page.blocks:
                    block_text = ""
                    for paragraph in block.paragraphs:
                        for word in paragraph.words:
                            block_text += "".join(s.text for s in word.symbols) + " "
                    blocks.append({
                        "text": block_text.strip(),
                        "confidence": block.confidence,
                        "bounding_box": [
                            {"x": v.x, "y": v.y}
                            for v in block.bounding_box.vertices
                        ],
                    })

            logger.info(f"OCR completado. Caracteres extraídos: {len(full_text)}")
            return {"full_text": full_text, "blocks": blocks}

        except RuntimeError:
            raise
        except Exception as e:
            last_error = e
            logger.warning(f"Intento OCR {attempt + 1}/{max_retries + 1} falló: {e}")
            if attempt == max_retries:
                break

    raise RuntimeError(
        f"El OCR falló después de {max_retries + 1} intentos. "
        f"Último error: {last_error}"
    )
