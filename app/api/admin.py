from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models import User, Analysis, Analytics
from app.schemas import UserResponse
from app.api.auth import require_admin

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.get("/users", response_model=list[UserResponse])
def get_all_users(db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    users = db.query(User).all()
    return users


@router.get("/analytics/stats")
def get_analytics_stats(db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    total_analyses = db.query(Analysis).count()
    total_users = db.query(User).count()
    total_events = db.query(Analytics).count()

    return {
        "total_analyses": total_analyses,
        "total_users": total_users,
        "total_events": total_events,
    }


@router.put("/users/{user_id}/role")
def update_user_role(
    user_id: int,
    role: str,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    if role not in {"admin", "manager", "user"}:
        raise HTTPException(status_code=400, detail="Invalid role")

    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")

    db_user.role = role
    db_user.is_admin = role == "admin"
    db.commit()
    return {"status": "updated"}
