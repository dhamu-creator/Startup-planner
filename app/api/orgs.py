from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, timedelta, timezone
import secrets

from app.core.database import get_db
from app.api.auth import get_current_user
from app.models import Organization, Membership, Invite, User
from app.schemas import OrganizationCreate, OrganizationResponse, InviteCreate, InviteResponse

router = APIRouter(prefix="/api/orgs", tags=["organizations"])


@router.post("", response_model=OrganizationResponse)
def create_org(
    payload: OrganizationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    existing = db.query(Organization).filter(Organization.name == payload.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Organization name already exists")

    org = Organization(name=payload.name, owner_id=current_user.id)
    db.add(org)
    db.commit()
    db.refresh(org)

    membership = Membership(org_id=org.id, user_id=current_user.id, role="owner")
    db.add(membership)
    db.commit()

    return org


@router.get("", response_model=list[OrganizationResponse])
def list_orgs(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    org_ids = db.query(Membership.org_id).filter(Membership.user_id == current_user.id).all()
    ids = [row[0] for row in org_ids]
    if not ids:
        return []
    return db.query(Organization).filter(Organization.id.in_(ids)).all()


@router.post("/{org_id}/invites", response_model=InviteResponse)
def create_invite(
    org_id: int,
    payload: InviteCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    membership = db.query(Membership).filter(
        Membership.org_id == org_id,
        Membership.user_id == current_user.id,
        Membership.role.in_(["owner", "admin"]),
    ).first()
    if not membership:
        raise HTTPException(status_code=403, detail="Not allowed to invite for this org")

    token = secrets.token_urlsafe(24)
    expires_at = datetime.now(timezone.utc) + timedelta(days=7)
    invite = Invite(
        org_id=org_id,
        email=payload.email,
        role=payload.role,
        token=token,
        expires_at=expires_at,
    )
    db.add(invite)
    db.commit()
    db.refresh(invite)
    return invite


@router.post("/invites/accept")
def accept_invite(
    token: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    invite = db.query(Invite).filter(Invite.token == token, Invite.status == "pending").first()
    if not invite:
        raise HTTPException(status_code=404, detail="Invite not found")
    if invite.expires_at and invite.expires_at < datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="Invite expired")

    existing = db.query(Membership).filter(
        Membership.org_id == invite.org_id,
        Membership.user_id == current_user.id,
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Already a member")

    membership = Membership(org_id=invite.org_id, user_id=current_user.id, role=invite.role)
    db.add(membership)
    invite.status = "accepted"
    db.commit()

    return {"status": "accepted"}
