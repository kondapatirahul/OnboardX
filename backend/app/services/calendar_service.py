from sqlalchemy import or_
from fastapi import HTTPException
from app.models.models import CalendarEvent


def org_id(user):
    if not user.organization_id:
        raise HTTPException(403, 'Organization membership required')
    return user.organization_id


def list_events(db, user, start, end, filters=None):
    query = db.query(CalendarEvent).filter(CalendarEvent.organization_id == org_id(user))
    if user.role.value not in ('HR_ADMIN', 'SUPER_ADMIN'):
        employee_id = user.employee.id if user.employee else None
        query = query.filter(or_(CalendarEvent.employee_id.is_(None), CalendarEvent.employee_id == employee_id))
    if start:
        query = query.filter(or_(CalendarEvent.end_date >= start, CalendarEvent.end_date.is_(None) & (CalendarEvent.start_date >= start)))
    if end:
        query = query.filter(CalendarEvent.start_date < end)
    if filters:
        if filters.audience == "organization":
            query = query.filter(CalendarEvent.employee_id.is_(None))
        elif filters.audience == "personal":
            query = query.filter(CalendarEvent.employee_id.is_not(None))
        if filters.duration == "timed":
            query = query.filter(CalendarEvent.end_date > CalendarEvent.start_date)
        elif filters.duration == "instant":
            query = query.filter(or_(CalendarEvent.end_date.is_(None), CalendarEvent.end_date == CalendarEvent.start_date))
        if filters.event_type:
            query = query.filter(CalendarEvent.event_type == filters.event_type)
        if filters.search.strip():
            term = filters.search.strip()
            title_match = CalendarEvent.title.icontains(term, autoescape=True)
            description_match = CalendarEvent.description.icontains(term, autoescape=True)
            if filters.search_scope == "title":
                query = query.filter(title_match)
            elif filters.search_scope == "description":
                query = query.filter(description_match)
            else:
                query = query.filter(or_(title_match, description_match))
    ordering = CalendarEvent.start_date.desc() if filters and filters.sort == "latest" else CalendarEvent.start_date.asc()
    return query.order_by(ordering, CalendarEvent.id).limit(1000).all()


def save_event(db, user, data, event_id=None):
    if event_id:
        event = db.query(CalendarEvent).filter_by(id=event_id, organization_id=org_id(user)).first()
        if not event:
            raise HTTPException(404, 'Event not found')
        for key, value in data.model_dump().items():
            setattr(event, key, value)
    else:
        event = CalendarEvent(organization_id=org_id(user), created_by=user.id, **data.model_dump())
        db.add(event)
    db.commit()
    db.refresh(event)
    return event


def delete_event(db, user, event_id):
    event = db.query(CalendarEvent).filter_by(id=event_id, organization_id=org_id(user)).first()
    if not event:
        raise HTTPException(404, 'Event not found')
    db.delete(event)
    db.commit()
