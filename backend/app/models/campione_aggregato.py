from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


# READY_FOR_MIGRATION
class CampioneAggregato(Base):
    __tablename__ = "campioni_aggregati"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    sessione_id: Mapped[int] = mapped_column(ForeignKey("sessioni.id"), nullable=False, index=True)
    giunto_id: Mapped[int] = mapped_column(Integer, nullable=False)  # 0-11
    torque_medio: Mapped[float] = mapped_column(Float, nullable=False)
    angular_velocity_media: Mapped[float] = mapped_column(Float, nullable=False)
    temperatura_media: Mapped[float] = mapped_column(Float, nullable=False)
    n_campioni: Mapped[int] = mapped_column(Integer, nullable=False)
    ts_inizio: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    ts_fine: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    sessione: Mapped["Sessione"] = relationship(back_populates="campioni_aggregati")  # noqa: F821
