from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_token
from app.models import Template, Membership, User
from app.schemas import TemplateCreate, TemplateResponse

router = APIRouter(prefix="/api/templates", tags=["templates"])


def _require_org_access(db: Session, org_id: int, user_id: int) -> None:
    membership = db.query(Membership).filter(
        Membership.org_id == org_id,
        Membership.user_id == user_id,
    ).first()
    if not membership:
        raise HTTPException(status_code=403, detail="No access to this organization")


def _get_user_from_header(db: Session, authorization: str | None) -> User | None:
    if not authorization:
        return None
    if not authorization.startswith("Bearer "):
        return None
    token = authorization.split(" ", 1)[1].strip()
    email = decode_token(token)
    if not email:
        return None
    return db.query(User).filter(User.email == email).first()


@router.post("", response_model=TemplateResponse)
def create_template(
    payload: TemplateCreate,
    db: Session = Depends(get_db),
    authorization: str | None = Header(default=None),
):
    current_user = _get_user_from_header(db, authorization)

    if payload.org_id:
        if not current_user:
            raise HTTPException(status_code=401, detail="Authorization required for org templates")
        _require_org_access(db, payload.org_id, current_user.id)

    template = Template(
        org_id=payload.org_id,
        title=payload.title,
        industry=payload.industry,
        prompt=payload.prompt,
    )
    db.add(template)
    db.commit()
    db.refresh(template)
    return template


@router.get("", response_model=list[TemplateResponse])
def list_templates(
    org_id: int | None = None,
    db: Session = Depends(get_db),
    authorization: str | None = Header(default=None),
):
    current_user = _get_user_from_header(db, authorization)

    if org_id:
        if not current_user:
            raise HTTPException(status_code=401, detail="Authorization required for org templates")
        _require_org_access(db, org_id, current_user.id)
        return db.query(Template).filter(Template.org_id == org_id).all()

    return db.query(Template).filter(Template.org_id == None).all()
