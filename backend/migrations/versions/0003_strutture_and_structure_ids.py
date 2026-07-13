"""strutture and structure ids

Revision ID: 0003
Revises: 0002
Create Date: 2026-06-23

NOTE (BB-06): `struttura_nome` su robots e utenti è già creata in 0001 (initial schema).
Questa migrazione aggiunge solo `struttura_id` FK verso la nuova tabella `strutture`.
La catena 0001 → 0002 → 0003 è corretta: non c'è schema drift.
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0003"
down_revision: Union[str, None] = "0002"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "strutture",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("nome", sa.String(255), nullable=False),
        sa.Column("indirizzo", sa.String(255), nullable=True),
        sa.Column("referente", sa.String(255), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_strutture_id", "strutture", ["id"])
    op.create_index("ix_strutture_nome", "strutture", ["nome"], unique=True)

    op.add_column("utenti", sa.Column("struttura_id", sa.Integer(), nullable=True))
    op.create_index("ix_utenti_struttura_id", "utenti", ["struttura_id"])
    op.create_foreign_key(
        "fk_utenti_struttura_id_strutture",
        "utenti",
        "strutture",
        ["struttura_id"],
        ["id"],
    )

    op.add_column("robots", sa.Column("struttura_id", sa.Integer(), nullable=True))
    op.create_index("ix_robots_struttura_id", "robots", ["struttura_id"])
    op.create_foreign_key(
        "fk_robots_struttura_id_strutture",
        "robots",
        "strutture",
        ["struttura_id"],
        ["id"],
    )


def downgrade() -> None:
    op.drop_constraint("fk_robots_struttura_id_strutture", "robots", type_="foreignkey")
    op.drop_index("ix_robots_struttura_id", table_name="robots")
    op.drop_column("robots", "struttura_id")

    op.drop_constraint("fk_utenti_struttura_id_strutture", "utenti", type_="foreignkey")
    op.drop_index("ix_utenti_struttura_id", table_name="utenti")
    op.drop_column("utenti", "struttura_id")

    op.drop_index("ix_strutture_nome", table_name="strutture")
    op.drop_index("ix_strutture_id", table_name="strutture")
    op.drop_table("strutture")
