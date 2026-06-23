"""initial schema all models

Revision ID: 0001
Revises:
Create Date: 2026-06-23

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Enums
    robotstato = sa.Enum(
        "DISPONIBILE", "IN_USO", "MANUTENZIONE", "DISMESSO", name="robotstato"
    )
    ruoloutente = sa.Enum("operatore", "paziente", name="ruoloutente")
    tipologiapolizza = sa.Enum("fissa", "variabile", "ibrida", name="tipologiapolizza")
    statopagamento = sa.Enum(
        "PENDING", "AUTHORIZED", "SETTLED", "FAILED", name="statopagamento"
    )
    statomanutenzione = sa.Enum(
        "PENDING", "FATTURATO", "ANNULLATO", name="statomanutenzione"
    )
    directionenum = sa.Enum("INBOUND", "OUTBOUND", name="directionenum")
    esitoenum = sa.Enum("OK", "FAILED", "INVALID", name="esitoenum")

    # utenti
    op.create_table(
        "utenti",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("email", sa.String(255), nullable=False),
        sa.Column("hashed_password", sa.String(255), nullable=False),
        sa.Column("nome", sa.String(100), nullable=False),
        sa.Column("cognome", sa.String(100), nullable=False),
        sa.Column("ruolo", ruoloutente, nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("codice_fiscale", sa.String(16), nullable=True),
        sa.Column("data_nascita", sa.DateTime(timezone=True), nullable=True),
        sa.Column("struttura_nome", sa.String(255), nullable=True),
        sa.Column("fcm_token", sa.String(512), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_utenti_id", "utenti", ["id"])
    op.create_index("ix_utenti_email", "utenti", ["email"], unique=True)
    op.create_index("ix_utenti_codice_fiscale", "utenti", ["codice_fiscale"], unique=True)

    # robots
    op.create_table(
        "robots",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("modello", sa.String(100), nullable=False),
        sa.Column("numero_serie", sa.String(100), nullable=False),
        sa.Column("data_acquisizione", sa.DateTime(timezone=True), nullable=False),
        sa.Column("W_soglia", sa.Float(), nullable=False),
        sa.Column("stato", robotstato, nullable=False, server_default="DISPONIBILE"),
        sa.Column("struttura_nome", sa.String(255), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_robots_id", "robots", ["id"])
    op.create_index("ix_robots_numero_serie", "robots", ["numero_serie"], unique=True)

    # sessioni
    op.create_table(
        "sessioni",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("robot_id", sa.Integer(), nullable=False),
        sa.Column("utente_id", sa.Integer(), nullable=False),
        sa.Column("ts_inizio", sa.DateTime(timezone=True), nullable=False),
        sa.Column("ts_fine", sa.DateTime(timezone=True), nullable=True),
        sa.Column("energia_wh", sa.Float(), nullable=True),
        sa.Column("W_cumulativo", sa.Float(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.ForeignKeyConstraint(["robot_id"], ["robots.id"]),
        sa.ForeignKeyConstraint(["utente_id"], ["utenti.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_sessioni_id", "sessioni", ["id"])
    op.create_index("ix_sessioni_robot_id", "sessioni", ["robot_id"])
    op.create_index("ix_sessioni_utente_id", "sessioni", ["utente_id"])

    # polizze
    op.create_table(
        "polizze",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("utente_id", sa.Integer(), nullable=False),
        sa.Column("robot_id", sa.Integer(), nullable=False),
        sa.Column("tipologia", tipologiapolizza, nullable=False),
        sa.Column("canone_base", sa.Integer(), nullable=False),
        sa.Column("sconto_percentuale", sa.Float(), nullable=False, server_default="0"),
        sa.Column("data_inizio", sa.Date(), nullable=False),
        sa.Column("data_scadenza", sa.Date(), nullable=True),
        sa.Column("attiva", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.ForeignKeyConstraint(["utente_id"], ["utenti.id"]),
        sa.ForeignKeyConstraint(["robot_id"], ["robots.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_polizze_id", "polizze", ["id"])
    op.create_index("ix_polizze_utente_id", "polizze", ["utente_id"])
    op.create_index("ix_polizze_robot_id", "polizze", ["robot_id"])

    # pagamenti
    op.create_table(
        "pagamenti",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("polizza_id", sa.Integer(), nullable=False),
        sa.Column("importo_centesimi", sa.Integer(), nullable=False),
        sa.Column("nexi_payment_id", sa.String(255), nullable=True),
        sa.Column("stato", statopagamento, nullable=False, server_default="PENDING"),
        sa.Column("data_esecuzione", sa.DateTime(timezone=True), nullable=True),
        sa.Column("retry_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.ForeignKeyConstraint(["polizza_id"], ["polizze.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_pagamenti_id", "pagamenti", ["id"])
    op.create_index("ix_pagamenti_polizza_id", "pagamenti", ["polizza_id"])
    op.create_index("ix_pagamenti_nexi_payment_id", "pagamenti", ["nexi_payment_id"])

    # tokens
    op.create_table(
        "tokens",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("utente_id", sa.Integer(), nullable=False),
        sa.Column("data", sa.Date(), nullable=False),
        sa.Column("punteggio_giornaliero", sa.Integer(), nullable=False),
        sa.Column("sconto_percentuale", sa.Float(), nullable=False, server_default="0"),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.ForeignKeyConstraint(["utente_id"], ["utenti.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_tokens_id", "tokens", ["id"])
    op.create_index("ix_tokens_utente_id", "tokens", ["utente_id"])
    op.create_index("ix_tokens_data", "tokens", ["data"])

    # manutenzioni
    op.create_table(
        "manutenzioni",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("sessione_id", sa.Integer(), nullable=False),
        sa.Column("robot_id", sa.Integer(), nullable=False),
        sa.Column("indice_usura_rilevato", sa.Float(), nullable=False),
        sa.Column("importo", sa.Integer(), nullable=True),
        sa.Column("stato", statomanutenzione, nullable=False, server_default="PENDING"),
        sa.Column("note_tecnico", sa.Text(), nullable=True),
        sa.Column("data_intervento", sa.DateTime(timezone=True), nullable=True),
        sa.Column("tecnico_nome", sa.String(255), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.ForeignKeyConstraint(["sessione_id"], ["sessioni.id"]),
        sa.ForeignKeyConstraint(["robot_id"], ["robots.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_manutenzioni_id", "manutenzioni", ["id"])
    op.create_index("ix_manutenzioni_sessione_id", "manutenzioni", ["sessione_id"])
    op.create_index("ix_manutenzioni_robot_id", "manutenzioni", ["robot_id"])

    # anomaly_logs
    op.create_table(
        "anomaly_logs",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("sessione_id", sa.Integer(), nullable=False),
        sa.Column("timestamp", sa.DateTime(timezone=True), nullable=False),
        sa.Column("giunto_index", sa.Integer(), nullable=False),
        sa.Column("valore_coppia", sa.Float(), nullable=False),
        sa.Column("valore_temperatura", sa.Float(), nullable=False),
        sa.Column("motivo", sa.String(50), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.ForeignKeyConstraint(["sessione_id"], ["sessioni.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_anomaly_logs_id", "anomaly_logs", ["id"])
    op.create_index("ix_anomaly_logs_sessione_id", "anomaly_logs", ["sessione_id"])
    op.create_index("ix_anomaly_logs_timestamp", "anomaly_logs", ["timestamp"])

    # polizza_history
    op.create_table(
        "polizza_history",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("polizza_id", sa.Integer(), nullable=False),
        sa.Column("autore_id", sa.Integer(), nullable=True),
        sa.Column("campo_modificato", sa.String(100), nullable=False),
        sa.Column("valore_precedente", sa.Text(), nullable=True),
        sa.Column("valore_nuovo", sa.Text(), nullable=True),
        sa.Column("motivo", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.ForeignKeyConstraint(["polizza_id"], ["polizze.id"]),
        sa.ForeignKeyConstraint(["autore_id"], ["utenti.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_polizza_history_id", "polizza_history", ["id"])
    op.create_index("ix_polizza_history_polizza_id", "polizza_history", ["polizza_id"])

    # sconto_history
    op.create_table(
        "sconto_history",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("polizza_id", sa.Integer(), nullable=False),
        sa.Column("sconto_precedente", sa.Float(), nullable=False),
        sa.Column("sconto_nuovo", sa.Float(), nullable=False),
        sa.Column("causa", sa.String(50), nullable=False),
        sa.Column("dettaglio", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.ForeignKeyConstraint(["polizza_id"], ["polizze.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_sconto_history_id", "sconto_history", ["id"])
    op.create_index("ix_sconto_history_polizza_id", "sconto_history", ["polizza_id"])

    # notifica_preferenze
    op.create_table(
        "notifica_preferenze",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("utente_id", sa.Integer(), nullable=False),
        sa.Column("attivita", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("pagamenti", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("promemoria", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("inattivita", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.ForeignKeyConstraint(["utente_id"], ["utenti.id"]),
        sa.UniqueConstraint("utente_id"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_notifica_preferenze_id", "notifica_preferenze", ["id"])
    op.create_index(
        "ix_notifica_preferenze_utente_id", "notifica_preferenze", ["utente_id"]
    )

    # entry_logs
    op.create_table(
        "entry_logs",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column(
            "timestamp",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column("direzione", directionenum, nullable=False),
        sa.Column("tipo", sa.String(100), nullable=False),
        sa.Column("esito", esitoenum, nullable=False),
        sa.Column("payload_preview", sa.Text(), nullable=True),
        sa.Column("errore", sa.Text(), nullable=True),
        sa.Column("utente_id", sa.Integer(), nullable=True),
        sa.Column("sessione_id", sa.Integer(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_entry_logs_id", "entry_logs", ["id"])
    op.create_index("ix_entry_logs_timestamp", "entry_logs", ["timestamp"])
    op.create_index("ix_entry_logs_direzione", "entry_logs", ["direzione"])
    op.create_index("ix_entry_logs_utente_id", "entry_logs", ["utente_id"])
    op.create_index("ix_entry_logs_sessione_id", "entry_logs", ["sessione_id"])


def downgrade() -> None:
    op.drop_table("entry_logs")
    op.drop_table("notifica_preferenze")
    op.drop_table("sconto_history")
    op.drop_table("polizza_history")
    op.drop_table("anomaly_logs")
    op.drop_table("manutenzioni")
    op.drop_table("tokens")
    op.drop_table("pagamenti")
    op.drop_table("polizze")
    op.drop_table("sessioni")
    op.drop_table("robots")
    op.drop_table("utenti")

    sa.Enum(name="esitoenum").drop(op.get_bind())
    sa.Enum(name="directionenum").drop(op.get_bind())
    sa.Enum(name="statomanutenzione").drop(op.get_bind())
    sa.Enum(name="statopagamento").drop(op.get_bind())
    sa.Enum(name="tipologiapolizza").drop(op.get_bind())
    sa.Enum(name="ruoloutente").drop(op.get_bind())
    sa.Enum(name="robotstato").drop(op.get_bind())
