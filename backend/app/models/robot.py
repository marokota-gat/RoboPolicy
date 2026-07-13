import enum
from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Enum, Float, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class RobotStato(str, enum.Enum):
    DISPONIBILE = "DISPONIBILE"
    IN_USO = "IN_USO"
    MANUTENZIONE = "MANUTENZIONE"
    DISMESSO = "DISMESSO"


# READY_FOR_MIGRATION
class Robot(Base):
    __tablename__ = "robots"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    modello: Mapped[str] = mapped_column(String(100), nullable=False)
    numero_serie: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    data_acquisizione: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    W_soglia: Mapped[float] = mapped_column(Float, nullable=False)
    stato: Mapped[RobotStato] = mapped_column(
        Enum(RobotStato, name="robotstato"), default=RobotStato.DISPONIBILE, nullable=False
    )
    struttura_id: Mapped[Optional[int]] = mapped_column(ForeignKey("strutture.id"), nullable=True, index=True)
    struttura_nome: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    sessioni: Mapped[list["Sessione"]] = relationship(back_populates="robot")  # noqa: F821
    polizze: Mapped[list["Polizza"]] = relationship(back_populates="robot")  # noqa: F821
    struttura: Mapped[Optional["Struttura"]] = relationship(back_populates="robots")  # noqa: F821
