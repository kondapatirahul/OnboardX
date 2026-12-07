from fastapi import HTTPException
from sqlalchemy import func
from app.models.models import Organization, User, Department, Employee, AuditLog


def organization(db, user):
    if not user.organization_id:
        raise HTTPException(403, 'Organization membership required')
    row = db.query(Organization).filter_by(id=user.organization_id).first()
    if not row:
        raise HTTPException(404, 'Organization not found')
    return row


def overview(db, user):
    row = organization(db, user)
    result = {'name': row.name, 'active': row.is_active, 'created_at': row.created_at}
    if user.role.value in ('HR_ADMIN', 'SUPER_ADMIN'):
        result['code'] = row.slug
        result['departments'] = db.query(Department).filter_by(organization_id=row.id).count()
        result['employees'] = db.query(Employee).filter_by(organization_id=row.id).count()
        result['active_accounts'] = db.query(User).filter_by(organization_id=row.id, is_active=True).count()
        result['roles'] = [{'role': role.value, 'count': count} for role, count in db.query(User.role, func.count(User.id)).filter(User.organization_id == row.id, User.is_active.is_(True)).group_by(User.role).all()]
    return result


def rename(db, user, data):
    row = organization(db, user)
    if row.name != data.name:
        row.name = data.name
        db.add(AuditLog(organization_id=row.id, user_id=user.id, action='organization_renamed', resource_type='organization', resource_id=str(row.id)))
        db.commit()
    return overview(db, user)
