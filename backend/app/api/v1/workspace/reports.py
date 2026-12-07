from uuid import UUID
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.deps import require_hr_or_above
from app.db.session import get_db
from app.schemas.reports import OrganizationReport
from app.services.reports_service import report

router = APIRouter()

@router.get('', response_model=OrganizationReport)
def snapshot(department_id: UUID | None = None, db: Session = Depends(get_db), user=Depends(require_hr_or_above)):
    return report(db, user, department_id)
