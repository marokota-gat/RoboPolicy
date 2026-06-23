from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


# READY_FOR_MIGRATION
class AnomalyLog(Base):
    """Campioni motori scartati dalla validazione (coppia >50 N·m o temp >100°C)."""

    __tablename__ = "anomaly_logs"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    sessione_id: Mapped[int] = mapped_column(
        ForeignKey("sessioni.id"), nullable=False, index=True
    )
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    giunto_index: Mapped[int] = mapped_column(Integer, nullable=False)
    valore_coppia: Mapped[float] = mapped_column(Float, nullable=False)
    valore_temperatura: Mapped[float] = mapped_column(Float, nullable=False)
    motivo: Mapped[str] = mapped_column(String(50), nullable=False)  # "COPPIA" | "TEMPERATURA"
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
