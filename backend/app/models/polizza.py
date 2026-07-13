import enum
from datetime import date, datetime
from typing import Optional

from sqlalchemy import Date, DateTime, Enum, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class TipologiaPolizza(str, enum.Enum):
    FISSA = "fissa"
    VARIABILE = "variabile"
    IBRIDA = "ibrida"


# READY_FOR_MIGRATION
class Polizza(Base):
    __tablename__ = "polizze"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    utente_id: Mapped[int] = mapped_column(ForeignKey("utenti.id"), nullable=False, index=True)
    robot_id: Mapped[int] = mapped_column(ForeignKey("robots.id"), nullable=False, index=True)
    tipologia: Mapped[TipologiaPolizza] = mapped_column(
        Enum(TipologiaPolizza, name="tipologiapolizza", values_callable=lambda e: [m.value for m in e]),
        nullable=False,
    )
    canone_base: Mapped[int] = mapped_column(Integer, nullable=False)
    sconto_percentuale: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    data_inizio: Mapped[date] = mapped_column(Date, nullable=False)
    data_scadenza: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    attiva: Mapped[bool] = mapped_column(default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    utente: Mapped["Utente"] = relationship(back_populates="polizze")  # noqa: F821
    robot: Mapped["Robot"] = relationship(back_populates="polizze")  # noqa: F821
    pagamenti: Mapped[list["Pagamento"]] = relationship(back_populates="polizza")  # noqa: F821
    history: Mapped[list["PolizzaHistory"]] = relationship(back_populates="polizza")  # noqa: F821
    storico_sconti: Mapped[list["ScontoHistory"]] = relationship(back_populates="polizza")  # noqa: F821
