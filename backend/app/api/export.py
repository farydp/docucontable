import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.auth import get_current_user
from app.api.companies import _get_company_owned
from app.database import get_db
from app.models.document import Document
from app.models.user import User
from app.services import sheets_service, siigo_service

router = APIRouter(prefix="/companies/{company_id}/documents", tags=["export"])


async def _get_document(company_id: uuid.UUID, doc_id: uuid.UUID, db: AsyncSession) -> Document:
    result = await db.execute(
        select(Document)
        .options(selectinload(Document.items), selectinload(Document.third_party))
        .where(Document.id == doc_id, Document.company_id == company_id)
    )
    doc = result.scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Documento no encontrado")
    return doc


@router.post("/{doc_id}/export/sheets")
async def export_to_sheets(
    company_id: uuid.UUID,
    doc_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    company = await _get_company_owned(company_id, db, current_user)

    if not company.sheets_spreadsheet_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Esta empresa no tiene un Google Sheets configurado. "
                   "Actualice la empresa con 'sheets_spreadsheet_id'.",
        )

    document = await _get_document(company_id, doc_id, db)

    if document.status not in ("extracted", "reviewed"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"El documento debe estar en estado 'extracted' o 'reviewed' para exportar. Estado actual: {document.status}",
        )

    try:
        spreadsheet_url = await sheets_service.export_document(document, company.sheets_spreadsheet_id)
    except RuntimeError as e:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(e))

    document.status = "exported"
    document.export_destination = "sheets"
    document.exported_at = datetime.now(timezone.utc)
    await db.flush()

    return {
        "detail": "Documento exportado correctamente a Google Sheets",
        "spreadsheet_url": spreadsheet_url,
        "exported_at": document.exported_at.isoformat(),
    }


@router.post("/{doc_id}/export/siigo")
async def export_to_siigo(
    company_id: uuid.UUID,
    doc_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # TODO FASE 2: Implementar integración completa con Siigo
    # 1. Validar que la empresa tenga siigo_company_id configurado
    # 2. Llamar a siigo_service.export_to_siigo(doc_id)
    # 3. Actualizar status y exported_at del documento
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Integración con Siigo disponible en Fase 2. Use exportar a Google Sheets por ahora.",
    )
