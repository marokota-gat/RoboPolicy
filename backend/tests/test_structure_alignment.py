from __future__ import annotations

from datetime import datetime, timezone

import pytest

from app.core.security import hash_password
from app.models import (
    DirectionEnum,
    EntryLog,
    EsitoEnum,
    Pagamento,
    Polizza,
    Robot,
    RobotStato,
    RuoloUtente,
    StatoPagamento,
    Struttura,
    TipologiaPolizza,
    Utente,
)


async def _login_token(client, email: str, password: str) -> str:
    resp = await client.post(
        "/api/v1/auth/token",
        data={"username": email, "password": password},
    )
    assert resp.status_code == 200
    return resp.json()["access_token"]


@pytest.mark.asyncio
async def test_robot_assignment_and_comparazione_use_struttura_id(client, db_session):
    struttura_a = Struttura(nome="Centro A", indirizzo="Via A 1", referente="Dr. A")
    struttura_b = Struttura(nome="Centro B", indirizzo="Via B 2", referente="Dr. B")
    operatore = Utente(
        email="op-structure@test.com",
        hashed_password=hash_password("password123"),
        nome="Op",
        cognome="One",
        ruolo=RuoloUtente.OPERATORE,
    )
    db_session.add_all([struttura_a, struttura_b, operatore])
    await db_session.flush()

    robot_a = Robot(
        modello="Unitree Go2",
        numero_serie="RB-A",
        data_acquisizione=datetime.now(timezone.utc),
        W_soglia=1000.0,
        stato=RobotStato.DISPONIBILE,
        struttura_id=struttura_a.id,
        struttura_nome=struttura_a.nome,
    )
    robot_b = Robot(
        modello="Unitree Go2",
        numero_serie="RB-B",
        data_acquisizione=datetime.now(timezone.utc),
        W_soglia=1000.0,
        stato=RobotStato.DISPONIBILE,
        struttura_id=None,
        struttura_nome=None,
    )
    db_session.add_all([robot_a, robot_b])
    await db_session.commit()

    token = await _login_token(client, "op-structure@test.com", "password123")

    assign = await client.post(
        f"/api/v1/robots/{robot_b.id}/assegna",
        json={"struttura_id": struttura_b.id},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert assign.status_code == 200
    assign_data = assign.json()
    assert assign_data["struttura_id"] == struttura_b.id
    assert assign_data["struttura_nome"] == struttura_b.nome

    comp = await client.get(
        "/api/v1/robots/usura/comparazione",
        params={"struttura_id": struttura_a.id},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert comp.status_code == 200
    comp_data = comp.json()
    assert [row["robot_id"] for row in comp_data] == [robot_a.id]


@pytest.mark.asyncio
async def test_pazienti_and_payments_use_struttura_id(client, db_session):
    struttura = Struttura(nome="Clinica Nord", indirizzo="Via Roma 10", referente="Dr. Nord")
    operatore = Utente(
        email="op-pazienti@test.com",
        hashed_password=hash_password("password123"),
        nome="Op",
        cognome="Two",
        ruolo=RuoloUtente.OPERATORE,
    )
    patient = Utente(
        email="paz-structure@test.com",
        hashed_password=hash_password("password123"),
        nome="Marta",
        cognome="Verdi",
        ruolo=RuoloUtente.PAZIENTE,
        struttura_id=None,
        struttura_nome=None,
    )
    db_session.add_all([struttura, operatore, patient])
    await db_session.flush()
    patient.struttura_id = struttura.id
    patient.struttura_nome = struttura.nome
    robot = Robot(
        modello="Unitree Go2",
        numero_serie="RB-P",
        data_acquisizione=datetime.now(timezone.utc),
        W_soglia=1000.0,
        stato=RobotStato.DISPONIBILE,
        struttura_id=struttura.id,
        struttura_nome=struttura.nome,
    )
    db_session.add(robot)
    await db_session.flush()
    patient.struttura_id = struttura.id
    patient.struttura_nome = struttura.nome
    polizza = Polizza(
        utente_id=patient.id,
        robot_id=robot.id,
        tipologia=TipologiaPolizza.FISSA,
        canone_base=10000,
        sconto_percentuale=0.0,
        data_inizio=datetime.now(timezone.utc).date(),
        data_scadenza=None,
        attiva=True,
    )
    db_session.add(polizza)
    await db_session.flush()
    pagamento = Pagamento(
        polizza_id=polizza.id,
        importo_centesimi=9000,
        nexi_payment_id="nexi-1",
        stato=StatoPagamento.SETTLED,
    )
    db_session.add(pagamento)
    await db_session.commit()

    token = await _login_token(client, "op-pazienti@test.com", "password123")

    crea = await client.post(
        "/api/v1/pazienti",
        json={
            "email": "nuovo-pt@test.com",
            "password": "password123",
            "nome": "Nuovo",
            "cognome": "Paziente",
            "codice_fiscale": "RSSMRA80A01H501U",
            "struttura_id": struttura.id,
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    assert crea.status_code == 201
    crea_data = crea.json()
    assert crea_data["struttura_id"] == struttura.id

    lista = await client.get(
        "/api/v1/pazienti",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert lista.status_code == 200
    assert lista.json()["items"][0]["struttura_id"] == struttura.id

    search = await client.get(
        "/api/v1/pazienti/search",
        params={"q": "Marta"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert search.status_code == 200
    assert search.json()[0]["struttura"] == struttura.nome

    aggregato = await client.get(
        f"/api/v1/pazienti/{patient.id}/aggregato",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert aggregato.status_code == 200
    assert aggregato.json()["paziente"]["struttura_id"] == struttura.id

    report = await client.get(
        "/api/v1/pagamenti/report",
        params={"struttura_id": struttura.id, "formato": "csv"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert report.status_code == 200
    assert b"nexi-1" in report.content


@pytest.mark.asyncio
async def test_audit_alias_is_available(client, db_session, operatore):
    db_session.add(
        EntryLog(
            timestamp=datetime.now(timezone.utc),
            direzione=DirectionEnum.INBOUND,
            tipo="TEST",
            esito=EsitoEnum.OK,
            payload_preview="{}",
            errore=None,
            utente_id=operatore.id,
            sessione_id=None,
        )
    )
    await db_session.commit()

    token = await _login_token(client, "op@test.com", "password123")
    resp = await client.get(
        "/api/v1/sistema/audit",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 200
    assert resp.json()[0]["tipo"] == "TEST"
