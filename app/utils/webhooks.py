import httpx
from typing import Any

from app.models import Webhook


def trigger_webhooks(db, user_id: int | None, event: str, payload: dict[str, Any]) -> None:
    if not user_id:
        return

    hooks = (
        db.query(Webhook)
        .filter(Webhook.user_id == user_id, Webhook.event == event, Webhook.active == True)
        .all()
    )

    for hook in hooks:
        headers = {}
        if hook.secret:
            headers["X-Webhook-Secret"] = hook.secret
        try:
            httpx.post(hook.url, json=payload, headers=headers, timeout=5.0)
        except Exception:
            # Fail silently to avoid blocking requests on webhook errors
            continue
