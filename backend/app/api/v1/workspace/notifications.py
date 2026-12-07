from uuid import UUID
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.core.deps import get_current_user, require_hr_or_above
from app.db.session import get_db
from app.schemas.notifications import AnnouncementInput, InboxFilter, ReadState
from app.services import notification_center_service as service

router = APIRouter()

@router.get('')
def inbox(unread: bool = False, offset: int = Query(0, ge=0), limit: int = Query(20, ge=1, le=100), filters: InboxFilter = Depends(), db: Session = Depends(get_db), user=Depends(get_current_user)):
    return service.inbox(db, user, unread, offset, limit, filters.search, filters.category, filters.newest_first, filters.days)

@router.patch('/read-all')
def read_all(db: Session = Depends(get_db), user=Depends(get_current_user)):
    return service.mark(db, user)

@router.patch('/{notification_id}/read')
def read(notification_id: UUID, db: Session = Depends(get_db), user=Depends(get_current_user)):
    return service.mark(db, user, notification_id)

@router.get('/recipients')
def recipients(db: Session = Depends(get_db), user=Depends(require_hr_or_above)):
    return service.directory(db, user)

@router.post('/announcements', status_code=201)
def announce(data: AnnouncementInput, db: Session = Depends(get_db), user=Depends(require_hr_or_above)):
    return service.announce(db, user, data)

@router.delete('/read')
def clear_read(db: Session = Depends(get_db), user=Depends(get_current_user)):
    return service.clear_read(db, user)

@router.patch('/{notification_id}/state')
def change_state(notification_id: UUID, data: ReadState, db: Session = Depends(get_db), user=Depends(get_current_user)):
    return service.set_read_state(db, user, notification_id, data.is_read)
