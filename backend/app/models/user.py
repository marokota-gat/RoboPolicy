import enum
from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class RuoloUtente(str, enum.Enum):
    OPERATORE = "operatore"
    PAZIENTE = "paziente"


# READY_FOR_MIGRATION
class Utente(Base):
    """Utente del sistema: operatore B2B o paziente B2C."""

    __tablename__ = "utenti"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    nome: Mapped[str] = mapped_column(String(100), nullable=False)
    cognome: Mapped[str] = mapped_column(String(100), nullable=False)
    ruolo: Mapped[RuoloUtente] = mapped_column(
        Enum(RuoloUtente, name="ruoloutente", values_callable=lambda e: [m.value for m in e]),
        nullable=False,
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    codice_fiscale: Mapped[Optional[str]] = mapped_column(
        String(16), unique=True, nullable=True, index=True
    )
    data_nascita: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    struttura_id: Mapped[Optional[int]] = mapped_column(ForeignKey("strutture.id"), nullable=True, index=True)
    struttura_nome: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    fcm_token: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    sessioni: Mapped[list["Sessione"]] = relationship(back_populates="utente")  # noqa: F821
    polizze: Mapped[list["Polizza"]] = relationship(back_populates="utente")  # noqa: F821
    token_records: Mapped[list["Token"]] = relationship(back_populates="utente")  # noqa: F821
    notifica_prefs: Mapped[Optional["NotificaPreferenza"]] = relationship(back_populates="utente")  # noqa: F821
    struttura: Mapped[Optional["Struttura"]] = relationship(back_populates="utenti")  # noqa: F821
