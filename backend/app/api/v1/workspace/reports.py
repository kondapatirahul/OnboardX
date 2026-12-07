from uuid import UUID
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.deps import require_hr_or_above
from app.db.session import get_db
from app.schemas.reports import OrganizationReport, WorkforceSummary, StaffingReport, CourseCompletionReport
from app.services.reports_service import report, workforce_summary, staffing_report, course_completion_report

router = APIRouter()

@router.get('', response_model=OrganizationReport)
def snapshot(department_id: UUID | None = None, db: Session = Depends(get_db), user=Depends(require_hr_or_above)):
    return report(db, user, department_id)

@router.get('/workforce', response_model=WorkforceSummary)
def workforce(department_id: UUID | None = None, db: Session = Depends(get_db), user=Depends(require_hr_or_above)):
    return workforce_summary(db, user, department_id)


@router.get('/staffing', response_model=StaffingReport, description='Employee totals, assigned managers and staffing gaps by department.')
def staffing(department_id: UUID | None = None, db: Session = Depends(get_db), user=Depends(require_hr_or_above)):
    return staffing_report(db, user, department_id)

@router.get('/training-completion', response_model=CourseCompletionReport, description='Course assignment, completion and remaining counts, excluding cancelled assignments.')
def training_completion(department_id: UUID | None = None, db: Session = Depends(get_db), user=Depends(require_hr_or_above)):
    return course_completion_report(db, user, department_id)
