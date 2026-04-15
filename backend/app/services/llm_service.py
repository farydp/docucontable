import json
import logging

from app.config import get_settings
from app.schemas.extraction import ExtractionResult

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """Eres un asistente contable especializado en la normativa colombiana (DIAN).
Tu tarea es extraer datos estructurados de facturas y documentos contables colombianos.

Contexto del Plan Único de Cuentas (PUC) colombiano más relevante:
- 1105: Caja
- 1110: Bancos
- 1305: Clientes nacionales
- 1330: Anticipos y avances
- 2205: Proveedores nacionales
- 2335: Costos y gastos por pagar
- 2365: Retención en la fuente (retefuente)
- 2367: Impuesto a las ventas retenido (reteiva)
- 2368: Impuesto de industria y comercio retenido (reteica)
- 2408: IVA generado
- 4135: Comercio al por mayor y al por menor
- 5105: Gastos de personal
- 5110: Honorarios
- 5115: Impuestos (ICA, predial, etc.)
- 5120: Arrendamientos
- 5125: Contribuciones y afiliaciones
- 5130: Seguros
- 5135: Servicios (luz, agua, internet, teléfono)
- 5145: Mantenimiento y reparaciones
- 5150: Adecuaciones e instalaciones
- 5195: Diversos gastos operacionales
- 5205: Gastos no operacionales
- 6205: Compras de mercancía

Tarifas de IVA vigentes en Colombia: 0%, 5%, 19%.
Retenciones comunes: retefuente 1%-11% según concepto, reteica varía por ciudad.
Siempre responde ÚNICAMENTE con el JSON especificado, sin texto adicional."""

USER_PROMPT_TEMPLATE = """Extrae los datos contables del siguiente texto de documento:

---
{ocr_text}
---

Responde con este JSON exacto (completa todos los campos, usa null cuando no esté disponible):
{{
  "tipo_documento": "factura_compra|factura_venta|vale|recibo_caja|tiquete_pos|nota_credito|nota_debito|otro",
  "numero_documento": "string|null",
  "prefijo": "string|null",
  "cufe": "string|null",
  "fecha_emision": "YYYY-MM-DD|null",
  "fecha_vencimiento": "YYYY-MM-DD|null",
  "proveedor": {{
    "razon_social": "string|null",
    "tipo_documento": "NIT|CC|CE|PASAPORTE|null",
    "numero_documento": "string|null",
    "digito_verificacion": "string|null",
    "direccion": "string|null",
    "ciudad": "string|null",
    "telefono": "string|null",
    "email": "string|null"
  }},
  "cliente": {{
    "razon_social": "string|null",
    "tipo_documento": "NIT|CC|CE|PASAPORTE|null",
    "numero_documento": "string|null"
  }},
  "items": [],
  "subtotal": 0.00,
  "iva": 0.00,
  "rete_fuente": 0.00,
  "rete_ica": 0.00,
  "rete_iva": 0.00,
  "inc": 0.00,
  "total": 0.00,
  "moneda": "COP",
  "cuenta_puc_sugerida": "string",
  "categoria_contable": "string",
  "confianza": 0.95
}}"""


async def extract_document_data(ocr_text: str, max_retries: int = 2) -> ExtractionResult:
    """
    Envía el texto OCR al LLM configurado y retorna los datos estructurados.
    El proveedor se selecciona via LLM_PROVIDER en las variables de entorno.
    """
    settings = get_settings()
    provider = settings.LLM_PROVIDER.lower()

    last_error = None
    for attempt in range(max_retries + 1):
        try:
            raw_json = await _call_llm(provider, ocr_text, settings)
            data = json.loads(raw_json)
            return ExtractionResult(**data)
        except json.JSONDecodeError as e:
            last_error = e
            logger.warning(f"LLM retornó JSON inválido en intento {attempt + 1}: {e}")
        except Exception as e:
            last_error = e
            logger.warning(f"LLM falló en intento {attempt + 1}/{max_retries + 1}: {e}")

    logger.error(f"Extracción LLM falló después de {max_retries + 1} intentos: {last_error}")
    # Retornar resultado con baja confianza en lugar de fallar completamente
    return ExtractionResult(tipo_documento="otro", confianza=0.0)


async def _call_llm(provider: str, ocr_text: str, settings) -> str:
    """Despacha la llamada al proveedor LLM correcto."""
    user_prompt = USER_PROMPT_TEMPLATE.format(ocr_text=ocr_text[:8000])  # Límite de tokens

    if provider == "claude":
        return await _call_claude(user_prompt, settings)
    elif provider == "openai":
        # TODO FASE 2: Implementar integración con OpenAI
        # from openai import AsyncOpenAI
        # client = AsyncOpenAI(api_key=settings.LLM_API_KEY)
        # response = await client.chat.completions.create(...)
        raise NotImplementedError("Proveedor OpenAI no implementado. Configure LLM_PROVIDER=claude.")
    elif provider == "deepseek":
        # TODO FASE 2: Implementar integración con DeepSeek
        # URL base: https://api.deepseek.com/v1
        raise NotImplementedError("Proveedor DeepSeek no implementado. Configure LLM_PROVIDER=claude.")
    elif provider == "qwen":
        # TODO FASE 2: Implementar integración con Qwen
        # URL base: https://dashscope.aliyuncs.com/api/v1
        raise NotImplementedError("Proveedor Qwen no implementado. Configure LLM_PROVIDER=claude.")
    else:
        raise ValueError(f"Proveedor LLM desconocido: '{provider}'. Use: claude, openai, deepseek, qwen.")


async def _call_claude(user_prompt: str, settings) -> str:
    """Llama a la API de Anthropic Claude."""
    import anthropic

    client = anthropic.AsyncAnthropic(api_key=settings.LLM_API_KEY)
    message = await client.messages.create(
        model=settings.LLM_MODEL,
        max_tokens=4096,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_prompt}],
    )
    return message.content[0].text
