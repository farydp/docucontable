import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.auth import get_current_user
from app.api.companies import _get_company_owned
from app.database import get_db
from app.models.third_party import ThirdParty
from app.models.user import User
from app.schemas.company import ThirdPartyCreate, ThirdPartyResponse, ThirdPartyUpdate

router = APIRouter(prefix="/companies/{company_id}/thirds", tags=["third-parties"])


@router.post("/", response_model=ThirdPartyResponse, status_code=status.HTTP_201_CREATED)
async def create_third_party(
    company_id: uuid.UUID,
    body: ThirdPartyCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    await _get_company_owned(company_id, db, current_user)

    # Verificar unicidad
    existing = await db.execute(
        select(ThirdParty).where(
            ThirdParty.company_id == company_id,
            ThirdParty.tipo_documento == body.tipo_documento,
            ThirdParty.numero_documento == body.numero_documento,
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Ya existe un tercero con {body.tipo_documento} {body.numero_documento} en esta empresa",
        )

    third = ThirdParty(company_id=company_id, **body.model_dump())
    db.add(third)
    await db.flush()
    return third


@router.get("/", response_model=list[ThirdPartyResponse])
async def list_third_parties(
    company_id: uuid.UUID,
    tipo: str | None = Query(None),
    nombre: str | None = Query(None),
    nit: str | None = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    await _get_company_owned(company_id, db, current_user)
    query = select(ThirdParty).where(ThirdParty.company_id == company_id)

    if tipo:
        query = query.where(ThirdParty.tipo == tipo)
    if nombre:
        query = query.where(ThirdParty.razon_social.ilike(f"%{nombre}%"))
    if nit:
        query = query.where(ThirdParty.numero_documento.ilike(f"%{nit}%"))

    result = await db.execute(query.order_by(ThirdParty.razon_social))
    return result.scalars().all()


@router.get("/{third_id}", response_model=ThirdPartyResponse)
async def get_third_party(
    company_id: uuid.UUID,
    third_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    await _get_company_owned(company_id, db, current_user)
    result = await db.execute(
        select(ThirdParty).where(ThirdParty.id == third_id, ThirdParty.company_id == company_id)
    )
    third = result.scalar_one_or_none()
    if not third:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tercero no encontrado")
    return third


@router.put("/{third_id}", response_model=ThirdPartyResponse)
async def update_third_party(
    company_id: uuid.UUID,
    third_id: uuid.UUID,
    body: ThirdPartyUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    await _get_company_owned(company_id, db, current_user)
    result = await db.execute(
        select(ThirdParty).where(ThirdParty.id == third_id, ThirdParty.company_id == company_id)
    )
    third = result.scalar_one_or_none()
    if not third:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tercero no encontrado")

    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(third, field, value)
    await db.flush()
    return third


@router.delete("/{third_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_third_party(
    company_id: uuid.UUID,
    third_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    await _get_company_owned(company_id, db, current_user)
    result = await db.execute(
        select(ThirdParty).where(ThirdParty.id == third_id, ThirdParty.company_id == company_id)
    )
    third = result.scalar_one_or_none()
    if not third:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tercero no encontrado")
    await db.delete(third)
