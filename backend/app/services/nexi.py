"""
Nexi XPay sandbox integration — MIT_RECURRING payments.
"""
from __future__ import annotations

import httpx

from app.config import settings


async def create_recurring_order(
    polizza_id: int,
    importo_centesimi: int,
) -> dict:
    """
    POST /orders to Nexi XPay sandbox with MIT_RECURRING type.
    Returns Nexi response dict; on sandbox this returns a simulated paymentid.
    """
    payload = {
        "order": {
            "orderId": f"ROB-{polizza_id}-{importo_centesimi}",
            "amount": importo_centesimi,
            "currency": "EUR",
            "description": f"RoboPolicy canone polizza #{polizza_id}",
        },
        "paymentSession": {
            "actionType": "PAY",
            "recurrence": {
                "action": "MIT_RECURRING",
                "contractType": "RECURRING",
            },
        },
    }
    if not settings.nexi_api_key:
        # Sandbox stub response for local development
        return {
            "paymentid": f"SANDBOX-{polizza_id}",
            "orderId": payload["order"]["orderId"],
            "result": "OK",
        }

    async with httpx.AsyncClient(timeout=10.0) as client:
        resp = await client.post(
            f"{settings.nexi_base_url}/orders",
            json=payload,
            headers={"X-Api-Key": settings.nexi_api_key},
        )
        resp.raise_for_status()
        return resp.json()
