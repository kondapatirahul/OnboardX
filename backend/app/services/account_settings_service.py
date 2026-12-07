from fastapi import HTTPException
from app.core.security import hash_password, verify_password
from app.models.models import User, AuditLog


def account(user):
    return {'full_name': user.full_name, 'email': user.email, 'role': user.role.value, 'active': user.is_active}


def change_password(db, user, data):
    row = db.query(User).filter_by(id=user.id, is_active=True).with_for_update().first()
    if not row:
        raise HTTPException(401, 'Account unavailable')
    if not verify_password(data.current_password, row.hashed_password):
        raise HTTPException(400, 'Current password is incorrect')
    row.hashed_password = hash_password(data.new_password)
    db.add(AuditLog(organization_id=row.organization_id, user_id=row.id, action='password_changed', resource_type='user', resource_id=str(row.id)))
    db.commit()
    return {'message': 'Password changed successfully'}
