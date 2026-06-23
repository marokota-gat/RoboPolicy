from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


# READY_FOR_MIGRATION
class NotificaPreferenza(Base):
    """Preferenze opt-in/opt-out per le notifiche push di un paziente."""

    __tablename__ = "notifica_preferenze"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    utente_id: Mapped[int] = mapped_column(
        ForeignKey("utenti.id"), unique=True, nullable=False, index=True
    )
    attivita: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    pagamenti: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    promemoria: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    inattivita: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    utente: Mapped["Utente"] = relationship(back_populates="notifica_prefs")  # noqa: F821
