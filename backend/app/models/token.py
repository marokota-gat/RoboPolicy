from datetime import date, datetime

from sqlalchemy import Date, DateTime, Float, ForeignKey, Integer, func
from sqlalchemy.orm import Mapped, mapped_column

from sqlalchemy.orm import relationship

from app.database import Base


# READY_FOR_MIGRATION
class Token(Base):
    __tablename__ = "tokens"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    utente_id: Mapped[int] = mapped_column(ForeignKey("utenti.id"), nullable=False, index=True)
    data: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    punteggio_giornaliero: Mapped[int] = mapped_column(Integer, nullable=False)
    sconto_percentuale: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    utente: Mapped["Utente"] = relationship(back_populates="token_records")  # noqa: F821
