from datetime import datetime

from sqlalchemy import DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Struttura(Base):
    __tablename__ = "strutture"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    nome: Mapped[str] = mapped_column(String(255), nullable=False, unique=True, index=True)
    indirizzo: Mapped[str | None] = mapped_column(String(255), nullable=True)
    referente: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    robots: Mapped[list["Robot"]] = relationship(back_populates="struttura")  # noqa: F821
    utenti: Mapped[list["Utente"]] = relationship(back_populates="struttura")  # noqa: F821
