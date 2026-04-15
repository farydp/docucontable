import logging
import os
import uuid
from datetime import date
from pathlib import Path

import aiofiles
from fastapi import APIRouter, BackgroundTasks, Depends, File, HTTPException, Query, UploadFile, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.auth import get_current_user
from app.api.companies import _get_company_owned
from app.config import get_settings
from app.database import get_db
from app.models.document import Document
from app.models.document_item import DocumentItem
from app.models.third_party import ThirdParty
from app.models.user import User
from app.schemas.document import DocumentResponse, DocumentUpdate
from app.services import image_processor, ocr_service, llm_service

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/companies/{company_id}/documents", tags=["documents"])
settings = get_settings()

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".pdf"}


async def _load_document(
    company_id: uuid.UUID, doc_id: uuid.UUID, db: AsyncSession
) -> Document:
    result = await db.execute(
        select(Document)
        .options(selectinload(Document.items), selectinload(Document.third_party))
        .where(Document.id == doc_id, Document.company_id == company_id)
    )
    doc = result.scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Documento no encontrado")
    return doc


async def _run_pipeline(doc_id: uuid.UUID, image_bytes: bytes):
    """
    Pipeline completo: imagen → OCR → LLM → actualizar documento.
    Ejecutado en background por FastAPI BackgroundTasks.
    """
    from app.database import AsyncSessionLocal

    async with AsyncSessionLocal() as db:
        try:
            result = await db.execute(
                select(Document).options(selectinload(Document.items)).where(Document.id == doc_id)
            )
            document = result.scalar_one_or_none()
            if not document:
                logger.error(f"Documento {doc_id} no encontrado en pipeline.")
                return

            # 1. Preprocesar imagen
            try:
                processed_bytes = image_processor.process_image(image_bytes)
            except Exception as e:
                logger.warning(f"Preprocesamiento de imagen falló, usando original: {e}")
                processed_bytes = image_bytes

            # 2. OCR
            ocr_result = await ocr_service.extract_text(processed_bytes)
            document.raw_ocr_text = ocr_result.get("full_text", "")

            # 3. LLM extracción
            extraction = await llm_service.extract_document_data(document.raw_ocr_text)

            # Actualizar campos del documento
            document.extracted_data = extraction.model_dump()
            document.tipo_documento = extraction.tipo_documento
            document.numero_documento = extraction.numero_documento
            document.prefijo = extraction.prefijo
            document.cufe = extraction.cufe
            document.confianza_extraccion = extraction.confianza
            document.cuenta_puc_sugerida = extraction.cuenta_puc_sugerida
            document.moneda = extraction.moneda or "COP"

            if extraction.fecha_emision:
                try:
                    document.fecha_emision = date.fromisoformat(extraction.fecha_emision)
                except ValueError:
                    pass
            if extraction.fecha_vencimiento:
                try:
                    document.fecha_vencimiento = date.fromisoformat(extraction.fecha_vencimiento)
                except ValueError:
                    pass

            from decimal import Decimal
            document.subtotal = Decimal(str(extraction.subtotal))
            document.iva = Decimal(str(extraction.iva))
            document.rete_fuente = Decimal(str(extraction.rete_fuente))
            document.rete_ica = Decimal(str(extraction.rete_ica))
            document.rete_iva = Decimal(str(extraction.rete_iva))
            document.inc = Decimal(str(extraction.inc))
            document.total = Decimal(str(extraction.total))
            document.status = "extracted"

            # Buscar o crear tercero proveedor
            if extraction.proveedor.numero_documento:
                tp_result = await db.execute(
                    select(ThirdParty).where(
                        ThirdParty.company_id == document.company_id,
                        ThirdParty.numero_documento == extraction.proveedor.numero_documento,
                    )
                )
                third = tp_result.scalar_one_or_none()
                if not third and extraction.proveedor.razon_social:
                    third = ThirdParty(
                        company_id=document.company_id,
                        tipo="proveedor",
                        tipo_persona="juridica" if extraction.proveedor.tipo_documento == "NIT" else "natural",
                        razon_social=extraction.proveedor.razon_social,
                        tipo_documento=extraction.proveedor.tipo_documento or "NIT",
                        numero_documento=extraction.proveedor.numero_documento,
                        digito_verificacion=extraction.proveedor.digito_verificacion,
                        direccion=extraction.proveedor.direccion,
                        ciudad=extraction.proveedor.ciudad,
                        telefono=extraction.proveedor.telefono,
                        email=extraction.proveedor.email,
                    )
                    db.add(third)
                    await db.flush()
                if third:
                    document.third_party_id = third.id

            # Insertar ítems
            for existing_item in document.items:
                await db.delete(existing_item)

            for idx, item_data in enumerate(extraction.items):
                item = DocumentItem(
                    document_id=document.id,
                    descripcion=item_data.descripcion,
                    codigo_producto=item_data.codigo_producto,
                    unidad_medida=item_data.unidad_medida,
                    cantidad=Decimal(str(item_data.cantidad)),
                    precio_unitario=Decimal(str(item_data.precio_unitario)),
                    descuento=Decimal(str(item_data.descuento)),
                    subtotal=Decimal(str(item_data.subtotal)),
                    tarifa_iva=item_data.tarifa_iva,
                    valor_iva=Decimal(str(item_data.valor_iva)),
                    cuenta_puc=item_data.cuenta_puc_sugerida,
                    orden=idx,
                )
                db.add(item)

            await db.commit()
            logger.info(f"Pipeline completado para documento {doc_id}. Confianza: {extraction.confianza}")

        except Exception as e:
            await db.rollback()
            logger.error(f"Pipeline falló para documento {doc_id}: {e}", exc_info=True)
            # Marcar documento como fallido
            try:
                async with AsyncSessionLocal() as db2:
                    doc2 = await db2.get(Document, doc_id)
                    if doc2:
                        doc2.status = "pending"
                        doc2.notas = f"Error en pipeline: {str(e)[:200]}"
                        await db2.commit()
            except Exception:
                pass


@router.post("/upload", response_model=DocumentResponse, status_code=status.HTTP_202_ACCEPTED)
async def upload_document(
    company_id: uuid.UUID,
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    await _get_company_owned(company_id, db, current_user)

    # Validar extensión
    ext = Path(file.filename or "file.jpg").suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Tipo de archivo no permitido. Use: {', '.join(ALLOWED_EXTENSIONS)}",
        )

    # Guardar imagen
    upload_dir = Path(settings.UPLOAD_DIR) / str(company_id)
    upload_dir.mkdir(parents=True, exist_ok=True)

    doc_id = uuid.uuid4()
    filename = f"{doc_id}{ext}"
    file_path = upload_dir / filename

    image_bytes = await file.read()

    async with aiofiles.open(file_path, "wb") as f:
        await f.write(image_bytes)

    # Crear registro en DB
    document = Document(
        id=doc_id,
        company_id=company_id,
        image_path=str(file_path),
        tipo_documento="otro",
        status="pending",
    )
    db.add(document)
    await db.flush()

    # Lanzar pipeline en background
    background_tasks.add_task(_run_pipeline, doc_id, image_bytes)

    return document


@router.get("/", response_model=list[DocumentResponse])
async def list_documents(
    company_id: uuid.UUID,
    status_filter: str | None = Query(None, alias="status"),
    tipo: str | None = Query(None),
    fecha_desde: date | None = Query(None),
    fecha_hasta: date | None = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    await _get_company_owned(company_id, db, current_user)
    query = (
        select(Document)
        .options(selectinload(Document.items), selectinload(Document.third_party))
        .where(Document.company_id == company_id)
    )
    if status_filter:
        query = query.where(Document.status == status_filter)
    if tipo:
        query = query.where(Document.tipo_documento == tipo)
    if fecha_desde:
        query = query.where(Document.fecha_emision >= fecha_desde)
    if fecha_hasta:
        query = query.where(Document.fecha_emision <= fecha_hasta)

    result = await db.execute(query.order_by(Document.created_at.desc()))
    return result.scalars().all()


@router.get("/{doc_id}", response_model=DocumentResponse)
async def get_document(
    company_id: uuid.UUID,
    doc_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    await _get_company_owned(company_id, db, current_user)
    return await _load_document(company_id, doc_id, db)


@router.put("/{doc_id}", response_model=DocumentResponse)
async def update_document(
    company_id: uuid.UUID,
    doc_id: uuid.UUID,
    body: DocumentUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    await _get_company_owned(company_id, db, current_user)
    document = await _load_document(company_id, doc_id, db)

    for field, value in body.model_dump(exclude_unset=True, exclude={"items"}).items():
        setattr(document, field, value)

    if body.items is not None:
        for existing in document.items:
            await db.delete(existing)
        from decimal import Decimal
        for idx, item_data in enumerate(body.items):
            item = DocumentItem(
                document_id=document.id,
                descripcion=item_data.descripcion or "",
                cantidad=item_data.cantidad or Decimal("1"),
                precio_unitario=item_data.precio_unitario or Decimal("0"),
                subtotal=item_data.subtotal or Decimal("0"),
                orden=idx,
            )
            for f, v in item_data.model_dump(exclude_unset=True, exclude={"descripcion", "cantidad", "precio_unitario", "subtotal"}).items():
                if v is not None:
                    setattr(item, f, v)
            db.add(item)

    document.status = "reviewed"
    await db.flush()
    return await _load_document(company_id, doc_id, db)


@router.delete("/{doc_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_document(
    company_id: uuid.UUID,
    doc_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    await _get_company_owned(company_id, db, current_user)
    document = await _load_document(company_id, doc_id, db)
    await db.delete(document)
