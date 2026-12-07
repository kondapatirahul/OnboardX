from datetime import datetime, timezone
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session
from app.core.deps import get_current_user, require_hr_or_above
from app.db.session import get_db
from app.schemas.calendar import EventInput, EventFilter
from app.services import calendar_service as service

router = APIRouter()


def utc_naive(value):
    return value.astimezone(timezone.utc).replace(tzinfo=None) if value and value.tzinfo else value

@router.get('', summary='List calendar events', description='Filter by date, type, duration, audience and search text. Personal events remain subject to employee access restrictions.')
def events(start: datetime | None = None, end: datetime | None = None, filters: EventFilter = Depends(), db: Session = Depends(get_db), user=Depends(get_current_user)):
    start, end = utc_naive(start), utc_naive(end)
    if start and end and start >= end:
        raise HTTPException(422, 'Invalid date range')
    return service.list_events(db, user, start, end, filters)

@router.post('', status_code=201)
def create(data: EventInput, db: Session = Depends(get_db), user=Depends(require_hr_or_above)):
    return service.save_event(db, user, data)

@router.put('/{event_id}')
def update(event_id: UUID, data: EventInput, db: Session = Depends(get_db), user=Depends(require_hr_or_above)):
    return service.save_event(db, user, data, event_id)

@router.delete('/{event_id}', status_code=204)
def remove(event_id: UUID, db: Session = Depends(get_db), user=Depends(require_hr_or_above)):
    service.delete_event(db, user, event_id)
    return Response(status_code=204)
