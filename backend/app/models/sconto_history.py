from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Float, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


# READY_FOR_MIGRATION
class ScontoHistory(Base):
    """Storico variazioni automatiche dello sconto applicato a una polizza."""

    __tablename__ = "sconto_history"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    polizza_id: Mapped[int] = mapped_column(
        ForeignKey("polizze.id"), nullable=False, index=True
    )
    sconto_precedente: Mapped[float] = mapped_column(Float, nullable=False)
    sconto_nuovo: Mapped[float] = mapped_column(Float, nullable=False)
    causa: Mapped[str] = mapped_column(String(50), nullable=False)  # "TOKEN" | "USURA" | "MANUALE"
    dettaglio: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    polizza: Mapped["Polizza"] = relationship(back_populates="storico_sconti")  # noqa: F821
