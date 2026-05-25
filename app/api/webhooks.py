from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.api.auth import get_current_user
from app.models import Webhook, User
from app.schemas import WebhookCreate, WebhookResponse

router = APIRouter(prefix="/api/webhooks", tags=["webhooks"])


@router.post("", response_model=WebhookResponse)
def create_webhook(
    payload: WebhookCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    hook = Webhook(
        user_id=current_user.id,
        url=payload.url,
        event=payload.event,
        secret=payload.secret,
        active=True,
    )
    db.add(hook)
    db.commit()
    db.refresh(hook)
    return hook


@router.get("", response_model=list[WebhookResponse])
def list_webhooks(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    hooks = db.query(Webhook).filter(Webhook.user_id == current_user.id).all()
    return hooks


@router.post("/{hook_id}/deactivate")
def deactivate_webhook(
    hook_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    hook = db.query(Webhook).filter(Webhook.id == hook_id, Webhook.user_id == current_user.id).first()
    if not hook:
        raise HTTPException(status_code=404, detail="Webhook not found")
    hook.active = False
    db.commit()
    return {"status": "deactivated"}
