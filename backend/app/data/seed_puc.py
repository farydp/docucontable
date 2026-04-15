"""
Seed del PUC colombiano para una empresa.
Invocado desde POST /companies/{id}/puc/seed
"""
import uuid
import logging

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete

from app.models.puc_account import PucAccount
from app.data.puc_colombia import PUC_ACCOUNTS

logger = logging.getLogger(__name__)


async def seed_puc_for_company(company_id: uuid.UUID, db: AsyncSession) -> int:
    """
    Inserta las cuentas PUC estándar colombianas para una empresa.
    Si ya existen cuentas, las omite (no duplica).
    Retorna el número de cuentas insertadas.
    """
    # Verificar cuentas existentes
    existing = await db.execute(
        select(PucAccount.codigo).where(PucAccount.company_id == company_id)
    )
    existing_codes = {row[0] for row in existing.fetchall()}

    new_accounts = []
    for account_data in PUC_ACCOUNTS:
        if account_data["codigo"] not in existing_codes:
            new_accounts.append(
                PucAccount(
                    id=uuid.uuid4(),
                    company_id=company_id,
                    codigo=account_data["codigo"],
                    nombre=account_data["nombre"],
                    clase=account_data["clase"],
                    naturaleza=account_data["naturaleza"],
                    is_active=True,
                )
            )

    if new_accounts:
        db.add_all(new_accounts)
        await db.flush()
        logger.info(f"Sembradas {len(new_accounts)} cuentas PUC para empresa {company_id}")

    return len(new_accounts)
