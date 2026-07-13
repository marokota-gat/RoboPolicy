from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Float, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


# READY_FOR_MIGRATION
class Sessione(Base):
    __tablename__ = "sessioni"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    robot_id: Mapped[int] = mapped_column(ForeignKey("robots.id"), nullable=False, index=True)
    utente_id: Mapped[int] = mapped_column(ForeignKey("utenti.id"), nullable=False, index=True)
    ts_inizio: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    ts_fine: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    energia_wh: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    W_cumulativo: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    robot: Mapped["Robot"] = relationship(back_populates="sessioni")  # noqa: F821
    utente: Mapped["Utente"] = relationship(back_populates="sessioni")  # noqa: F821
    manutenzioni: Mapped[list["Manutenzione"]] = relationship(back_populates="sessione")  # noqa: F821
    campioni_aggregati: Mapped[list["CampioneAggregato"]] = relationship(back_populates="sessione")  # noqa: F821
