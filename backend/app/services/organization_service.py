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

def members(db, user, filters):
    from sqlalchemy import or_
    from app.models.models import UserRole
    org = organization(db, user)
    query = db.query(User).filter_by(organization_id=org.id)
    if filters.active is not None:
        query = query.filter(User.is_active.is_(filters.active))
    if filters.role:
        query = query.filter(User.role == UserRole(filters.role))
    if filters.search.strip():
        term = filters.search.strip()
        name_match = User.full_name.icontains(term, autoescape=True)
        email_match = User.email.icontains(term, autoescape=True)
        if filters.search_scope == "name":
            query = query.filter(name_match)
        elif filters.search_scope == "email":
            query = query.filter(email_match)
        else:
            query = query.filter(or_(name_match, email_match))
    total = query.count()
    column = {"email": User.email, "name": User.full_name, "created": User.created_at}[filters.sort]
    ordering = column.desc() if filters.direction == "desc" else column.asc()
    rows = query.order_by(ordering, User.id).offset(filters.offset).limit(filters.limit).all()
    return {'total': total, 'items': [{'id': r.id, 'name': r.full_name, 'email': r.email, 'role': r.role.value, 'active': r.is_active, 'created_at': r.created_at} for r in rows]}

