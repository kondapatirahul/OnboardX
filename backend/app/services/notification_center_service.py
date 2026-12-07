from datetime import datetime, timedelta, timezone
from fastapi import HTTPException
from sqlalchemy import or_
from app.models.models import Notification, NotificationType, User


def owned(db, user):
    if not user.organization_id:
        raise HTTPException(403, 'Organization membership required')
    return db.query(Notification).filter_by(user_id=user.id, organization_id=user.organization_id)


def inbox(db, user, unread, offset, limit, search="", category=None, newest_first=True, days=None):
    base = owned(db, user)
    unread_count = base.filter(Notification.is_read.is_(False)).count()
    query = base.filter(Notification.is_read.is_(False)) if unread else base
    if days is not None:
        cutoff = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(days=int(days))
        query = query.filter(Notification.created_at >= cutoff)
    if category is not None:
        query = query.filter(Notification.type == category)
    if search.strip():
        term = search.strip()
        query = query.filter(or_(Notification.title.icontains(term, autoescape=True), Notification.message.icontains(term, autoescape=True)))
    ordering = Notification.created_at.desc() if newest_first else Notification.created_at.asc()
    return {'items': query.order_by(ordering, Notification.id).offset(offset).limit(limit).all(), 'total': query.count(), 'unread': unread_count}


def mark(db, user, notification_id=None):
    query = owned(db, user)
    if notification_id:
        row = query.filter_by(id=notification_id).first()
        if not row:
            raise HTTPException(404, 'Notification not found')
        row.is_read = True
        count = 1
    else:
        count = query.filter(Notification.is_read.is_(False)).update({'is_read': True}, synchronize_session=False)
    db.commit()
    return {'updated': count}


def recipients(db, user):
    if not user.organization_id:
        raise HTTPException(403, 'Organization membership required')
    return db.query(User).filter_by(organization_id=user.organization_id, is_active=True)


def directory(db, user):
    return [{'id': row.id, 'name': row.full_name, 'email': row.email} for row in recipients(db, user).order_by(User.full_name).limit(500).all()]


def announce(db, user, data):
    query = recipients(db, user)
    if not data.all_members:
        ids = set(data.recipient_ids)
        if not ids:
            raise HTTPException(422, 'Select recipients')
        rows = query.filter(User.id.in_(ids)).all()
        if len(rows) != len(ids):
            raise HTTPException(422, 'One or more recipients are unavailable')
    else:
        rows = query.all()
    db.add_all([Notification(user_id=row.id, organization_id=user.organization_id, type=NotificationType.GENERAL, title=data.title, message=data.message, is_read=False) for row in rows])
    db.commit()
    return {'sent': len(rows)}

def clear_read(db, user):
    count = owned(db, user).filter(Notification.is_read.is_(True)).delete(synchronize_session=False)
    db.commit()
    return {'deleted': count}

def set_read_state(db, user, notification_id, is_read):
    row = owned(db, user).filter_by(id=notification_id).first()
    if row is None:
        raise HTTPException(404, 'Notification not found')
    row.is_read = is_read
    db.commit()
    return {'id': row.id, 'is_read': row.is_read}
