from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import secrets
import hashlib
from datetime import datetime

from app.core.database import get_db
from app.api.auth import get_current_user
from app.models import ApiKey, User
from app.schemas import ApiKeyCreate, ApiKeyResponse, ApiKeyListItem

router = APIRouter(prefix="/api/keys", tags=["api-keys"])


def _hash_key(key: str) -> str:
    return hashlib.sha256(key.encode("utf-8")).hexdigest()


@router.post("", response_model=ApiKeyResponse)
def create_api_key(
    payload: ApiKeyCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    raw_key = secrets.token_urlsafe(32)
    key_hash = _hash_key(raw_key)

    db_key = ApiKey(user_id=current_user.id, name=payload.name, key_hash=key_hash)
    db.add(db_key)
    db.commit()
    db.refresh(db_key)

    return {
        "id": db_key.id,
        "name": db_key.name,
        "key": raw_key,
        "created_at": db_key.created_at,
    }


@router.get("", response_model=list[ApiKeyListItem])
def list_api_keys(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    keys = db.query(ApiKey).filter(ApiKey.user_id == current_user.id).all()
    return keys


@router.post("/{key_id}/revoke")
def revoke_api_key(
    key_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_key = db.query(ApiKey).filter(ApiKey.id == key_id, ApiKey.user_id == current_user.id).first()
    if not db_key:
        raise HTTPException(status_code=404, detail="API key not found")
    db_key.revoked = True
    db_key.last_used_at = datetime.utcnow()
    db.commit()
    return {"status": "revoked"}
