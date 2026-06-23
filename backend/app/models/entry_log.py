import enum
from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Enum, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class DirectionEnum(str, enum.Enum):
    INBOUND = "INBOUND"
    OUTBOUND = "OUTBOUND"


class EsitoEnum(str, enum.Enum):
    OK = "OK"
    FAILED = "FAILED"
    INVALID = "INVALID"


# READY_FOR_MIGRATION
class EntryLog(Base):
    """Audit log globale di ogni scambio inbound/outbound con il sistema esterno (Epic 5)."""

    __tablename__ = "entry_logs"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False, index=True
    )
    direzione: Mapped[DirectionEnum] = mapped_column(
        Enum(DirectionEnum, name="directionenum"), nullable=False, index=True
    )
    tipo: Mapped[str] = mapped_column(String(100), nullable=False)
    esito: Mapped[EsitoEnum] = mapped_column(
        Enum(EsitoEnum, name="esitoenum"), nullable=False
    )
    payload_preview: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    errore: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    utente_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True, index=True)
    sessione_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True, index=True)
