from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.core.deps import get_current_user
from app.db.session import get_db
from app.schemas.settings import PasswordChange, SecurityActivityPage, SecurityAction, SecurityWindow, SecurityOrder
from app.services import account_settings_service as service

router = APIRouter()

@router.get('')
def account(user=Depends(get_current_user)):
    return service.account(user)

@router.post('/password')
def password(data: PasswordChange, db: Session = Depends(get_db), user=Depends(get_current_user)):
    return service.change_password(db, user, data)

@router.get('/security-activity', response_model=SecurityActivityPage, description="Paginated security history with configurable page size and filter options.")
def security_activity(offset: int = Query(0, ge=0), limit: int = Query(20, ge=1, le=100), action: SecurityAction | None = None, days: SecurityWindow | None = None, order: SecurityOrder = "newest", db: Session = Depends(get_db), user=Depends(get_current_user)):
    return service.security_activity(db, user, offset, limit, action, int(days) if days else None, order)

