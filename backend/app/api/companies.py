import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.auth import get_current_user
from app.data.seed_puc import seed_puc_for_company
from app.database import get_db
from app.models.company import Company
from app.models.puc_account import PucAccount
from app.models.user import User
from app.schemas.company import CompanyCreate, CompanyResponse, CompanyUpdate, PucAccountResponse

router = APIRouter(prefix="/companies", tags=["companies"])


async def _get_company_owned(
    company_id: uuid.UUID,
    db: AsyncSession,
    current_user: User,
) -> Company:
    result = await db.execute(
        select(Company).where(Company.id == company_id, Company.owner_id == current_user.id)
    )
    company = result.scalar_one_or_none()
    if not company:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Empresa no encontrada o no tiene permisos para acceder a ella",
        )
    return company


@router.post("/", response_model=CompanyResponse, status_code=status.HTTP_201_CREATED)
async def create_company(
    body: CompanyCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    company = Company(owner_id=current_user.id, **body.model_dump())
    db.add(company)
    await db.flush()
    return company


@router.get("/", response_model=list[CompanyResponse])
async def list_companies(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Company).where(Company.owner_id == current_user.id).order_by(Company.created_at.desc())
    )
    return result.scalars().all()


@router.get("/{company_id}", response_model=CompanyResponse)
async def get_company(
    company_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await _get_company_owned(company_id, db, current_user)


@router.put("/{company_id}", response_model=CompanyResponse)
async def update_company(
    company_id: uuid.UUID,
    body: CompanyUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    company = await _get_company_owned(company_id, db, current_user)
    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(company, field, value)
    await db.flush()
    return company


@router.delete("/{company_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_company(
    company_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    company = await _get_company_owned(company_id, db, current_user)
    await db.delete(company)


@router.get("/{company_id}/puc", response_model=list[PucAccountResponse])
async def get_puc(
    company_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    await _get_company_owned(company_id, db, current_user)
    result = await db.execute(
        select(PucAccount)
        .where(PucAccount.company_id == company_id, PucAccount.is_active == True)
        .order_by(PucAccount.codigo)
    )
    return result.scalars().all()


@router.post("/{company_id}/puc/seed", status_code=status.HTTP_201_CREATED)
async def seed_puc(
    company_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    await _get_company_owned(company_id, db, current_user)
    inserted = await seed_puc_for_company(company_id, db)
    return {"detail": f"Se insertaron {inserted} cuentas PUC estándar colombianas"}
