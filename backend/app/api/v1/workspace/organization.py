from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.deps import get_current_user, require_hr_or_above
from app.db.session import get_db
from app.schemas.organization import OrganizationUpdate, MemberFilter
from app.services import organization_service as service

router = APIRouter()

@router.get('')
def overview(db: Session = Depends(get_db), user=Depends(get_current_user)):
    return service.overview(db, user)

@router.patch('')
def rename(data: OrganizationUpdate, db: Session = Depends(get_db), user=Depends(require_hr_or_above)):
    return service.rename(db, user, data)

@router.get('/members', summary="Search organization accounts", description="Filter by role, active status and name or email search; sort by name, email or account creation date in either direction.")
def members(filters: MemberFilter = Depends(), db: Session = Depends(get_db), user=Depends(require_hr_or_above)):
    return service.members(db, user, filters)

