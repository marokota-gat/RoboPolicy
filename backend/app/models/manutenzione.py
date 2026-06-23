import enum
from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Enum, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class StatoManutenzione(str, enum.Enum):
    PENDING = "PENDING"
    FATTURATO = "FATTURATO"
    ANNULLATO = "ANNULLATO"


# READY_FOR_MIGRATION
class Manutenzione(Base):
    """Manutenzione straordinaria generata al superamento di W_soglia."""

    __tablename__ = "manutenzioni"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    sessione_id: Mapped[int] = mapped_column(
        ForeignKey("sessioni.id"), nullable=False, index=True
    )
    robot_id: Mapped[int] = mapped_column(
        ForeignKey("robots.id"), nullable=False, index=True
    )
    indice_usura_rilevato: Mapped[float] = mapped_column(Float, nullable=False)
    importo: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    stato: Mapped[StatoManutenzione] = mapped_column(
        Enum(StatoManutenzione, name="statomanutenzione"),
        default=StatoManutenzione.PENDING,
        nullable=False,
    )
    note_tecnico: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    data_intervento: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    tecnico_nome: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    sessione: Mapped["Sessione"] = relationship(back_populates="manutenzioni")  # noqa: F821
