"""
FastAPI dependency injection for authentication and role-based access.
"""
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import decode_access_token
from app.database import get_db
from app.models.user import Utente

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/token")


async def get_current_utente(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db),
) -> Utente:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Credenziali non valide",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = decode_access_token(token)
        user_id: str | None = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    result = await db.execute(select(Utente).where(Utente.id == int(user_id)))
    utente = result.scalar_one_or_none()
    if utente is None or not utente.is_active:
        raise credentials_exception
    return utente


async def require_operatore(
    utente: Utente = Depends(get_current_utente),
) -> Utente:
    if utente.ruolo.value != "operatore":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Accesso riservato agli operatori B2B",
        )
    return utente


async def require_paziente(
    utente: Utente = Depends(get_current_utente),
) -> Utente:
    if utente.ruolo.value != "paziente":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Accesso riservato ai pazienti B2C",
        )
    return utente
