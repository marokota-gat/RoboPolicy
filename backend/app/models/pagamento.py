import enum
from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class StatoPagamento(str, enum.Enum):
    PENDING = "PENDING"
    AUTHORIZED = "AUTHORIZED"
    SETTLED = "SETTLED"
    FAILED = "FAILED"


# READY_FOR_MIGRATION
class Pagamento(Base):
    __tablename__ = "pagamenti"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    polizza_id: Mapped[int] = mapped_column(ForeignKey("polizze.id"), nullable=False, index=True)
    importo_centesimi: Mapped[int] = mapped_column(Integer, nullable=False)
    nexi_payment_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, index=True)
    stato: Mapped[StatoPagamento] = mapped_column(
        Enum(StatoPagamento, name="statopagamento"),
        default=StatoPagamento.PENDING,
        nullable=False,
    )
    data_esecuzione: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    retry_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    polizza: Mapped["Polizza"] = relationship(back_populates="pagamenti")  # noqa: F821
