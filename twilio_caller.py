"""
twilio_caller.py — Outbound phone call via Twilio when a Grafana anomaly fires.

Add to .env:
    TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
    TWILIO_AUTH_TOKEN=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
    TWILIO_FROM_NUMBER=+14155551234   # your Twilio number (E.164)
    ALERT_PHONE_NUMBER=+447911123456  # number to call (E.164)

Silently skips if any of those vars are missing.
"""

import asyncio
import html
import logging
import os

from twilio.rest import Client

log = logging.getLogger(__name__)


def _call_sync(alert_text: str) -> None:
    """Blocking Twilio call — runs in a thread-pool executor."""
    account_sid = os.environ["TWILIO_ACCOUNT_SID"]
    auth_token = os.environ["TWILIO_AUTH_TOKEN"]
    from_number = os.environ["TWILIO_FROM_NUMBER"]
    to_number = os.environ["ALERT_PHONE_NUMBER"]

    # Escape alert text so it's safe inside XML
    safe_text = html.escape(alert_text)

    twiml = (
        "<Response>"
        f'<Say voice="alice" language="en-GB">{safe_text}</Say>'
        "<Pause length='1'/>"
        "</Response>"
    )

    client = Client(account_sid, auth_token)
    call = client.calls.create(twiml=twiml, to=to_number, from_=from_number)
    log.info("[Twilio] Call placed %s → %s  SID=%s", from_number, to_number, call.sid)


async def make_alert_call(alert_text: str) -> None:
    """
    Place an outbound Twilio call that reads the anomaly alert aloud.
    No-op if TWILIO_ACCOUNT_SID or ALERT_PHONE_NUMBER are not configured.
    """
    if not os.getenv("TWILIO_ACCOUNT_SID") or not os.getenv("ALERT_PHONE_NUMBER"):
        log.debug("[Twilio] Not configured — skipping alert call")
        return

    try:
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, _call_sync, alert_text)
    except Exception as e:
        log.error("[Twilio] Failed to place alert call: %s", e)
