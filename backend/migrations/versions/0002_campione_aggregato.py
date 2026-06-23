"""campione aggregato

Revision ID: 0002
Revises: 0001
Create Date: 2026-06-23

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0002"
down_revision: Union[str, None] = "0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "campioni_aggregati",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("sessione_id", sa.Integer(), nullable=False),
        sa.Column("giunto_id", sa.Integer(), nullable=False),
        sa.Column("torque_medio", sa.Float(), nullable=False),
        sa.Column("angular_velocity_media", sa.Float(), nullable=False),
        sa.Column("temperatura_media", sa.Float(), nullable=False),
        sa.Column("n_campioni", sa.Integer(), nullable=False),
        sa.Column("ts_inizio", sa.DateTime(timezone=True), nullable=False),
        sa.Column("ts_fine", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["sessione_id"], ["sessioni.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_campioni_aggregati_id", "campioni_aggregati", ["id"])
    op.create_index("ix_campioni_aggregati_sessione_id", "campioni_aggregati", ["sessione_id"])


def downgrade() -> None:
    op.drop_index("ix_campioni_aggregati_sessione_id", table_name="campioni_aggregati")
    op.drop_index("ix_campioni_aggregati_id", table_name="campioni_aggregati")
    op.drop_table("campioni_aggregati")
