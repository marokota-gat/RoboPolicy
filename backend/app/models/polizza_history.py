from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


# READY_FOR_MIGRATION
class PolizzaHistory(Base):
    """Storico modifiche polizza (audit trail)."""

    __tablename__ = "polizza_history"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    polizza_id: Mapped[int] = mapped_column(
        ForeignKey("polizze.id"), nullable=False, index=True
    )
    autore_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("utenti.id"), nullable=True
    )
    campo_modificato: Mapped[str] = mapped_column(String(100), nullable=False)
    valore_precedente: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    valore_nuovo: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    motivo: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    polizza: Mapped["Polizza"] = relationship(back_populates="history")  # noqa: F821
