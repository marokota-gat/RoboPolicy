from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel, EmailStr
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import create_access_token, hash_password, verify_password
from app.database import get_db
from app.models.user import RuoloUtente, Utente

router = APIRouter(prefix="/auth", tags=["auth"])


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    nome: str
    cognome: str
    ruolo: RuoloUtente


class UtenteResponse(BaseModel):
    id: int
    email: str
    nome: str
    cognome: str
    ruolo: str
    is_active: bool

    model_config = {"from_attributes": True}


@router.post("/token", response_model=TokenResponse)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db),
) -> TokenResponse:
    result = await db.execute(select(Utente).where(Utente.email == form_data.username))
    utente = result.scalar_one_or_none()
    if not utente or not verify_password(form_data.password, utente.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email o password errati",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not utente.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account disabilitato")
    token = create_access_token(sub=str(utente.id), role=utente.ruolo.value)  # type: ignore[arg-type]
    return TokenResponse(access_token=token, token_type="bearer", role=utente.ruolo.value)


@router.post("/register", response_model=UtenteResponse, status_code=status.HTTP_201_CREATED)
async def register(body: RegisterRequest, db: AsyncSession = Depends(get_db)) -> Utente:
    existing = await db.execute(select(Utente).where(Utente.email == body.email))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email già registrata")
    utente = Utente(
        email=body.email,
        hashed_password=hash_password(body.password),
        nome=body.nome,
        cognome=body.cognome,
        ruolo=body.ruolo,
    )
    db.add(utente)
    await db.commit()
    await db.refresh(utente)
    return utente
