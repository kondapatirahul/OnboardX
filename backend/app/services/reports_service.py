from datetime import datetime, timezone
from sqlalchemy import func
from fastapi import HTTPException
from app.models.models import (Employee, Department, OnboardingInstance, TrainingAssignment,
    TrainingCourse, PerformanceGoal, PerformanceReview, LeaveRequest, AttendanceEntry)


def label(value):
    return getattr(value, 'value', value) or 'Unspecified'


def groups(query, column):
    return [{'name': label(key), 'value': count} for key, count in query.with_entities(column, func.count()).group_by(column).order_by(column).all()]


def report(db, user, department_id=None):
    org = user.organization_id
    if not org:
        raise HTTPException(403, 'Organization membership required')
    employees = db.query(Employee).filter(Employee.organization_id == org)
    if department_id:
        if not db.query(Department).filter_by(id=department_id, organization_id=org).first():
            raise HTTPException(404, 'Department not found')
        employees = employees.filter(Employee.department_id == department_id)
    ids = employees.with_entities(Employee.id)
    def scoped(model, employee_key):
        return db.query(model).filter(model.organization_id == org, employee_key.in_(ids))
    training = db.query(TrainingAssignment).join(TrainingCourse, TrainingCourse.id == TrainingAssignment.course_id).filter(TrainingCourse.organization_id == org, TrainingAssignment.employee_id.in_(ids))
    attendance = scoped(AttendanceEntry, AttendanceEntry.employee_id)
    sections = [
        ('Employee status', groups(employees, Employee.status)),
        ('Onboarding status', groups(scoped(OnboardingInstance, OnboardingInstance.employee_id), OnboardingInstance.status)),
        ('Training status', groups(training, TrainingAssignment.status)),
        ('Goal status', groups(scoped(PerformanceGoal, PerformanceGoal.owner_id), PerformanceGoal.status)),
        ('Review status', groups(scoped(PerformanceReview, PerformanceReview.employee_id), PerformanceReview.status)),
        ('Leave status', groups(scoped(LeaveRequest, LeaveRequest.employee_id), LeaveRequest.status)),
        ('Attendance records', [{'name':'Closed entries','value':attendance.filter(AttendanceEntry.check_out.is_not(None)).count()}, {'name':'Open entries','value':attendance.filter(AttendanceEntry.check_out.is_(None)).count()}]),
    ]
    return {'generated_at': datetime.now(timezone.utc).isoformat(), 'sections': [{'title': title, 'metrics': metrics} for title, metrics in sections]}

def workforce_summary(db, user, department_id=None):
    org = user.organization_id
    if not org:
        raise HTTPException(403, 'Organization membership required')
    employees = db.query(Employee).filter_by(organization_id=org)
    if department_id:
        if not db.query(Department).filter_by(id=department_id, organization_id=org).first():
            raise HTTPException(404, 'Department not found')
        employees = employees.filter_by(department_id=department_id)
    ids = employees.with_entities(Employee.id)
    return {
        'employees': employees.count(),
        'assigned_department': employees.filter(Employee.department_id.is_not(None)).count(),
        'assigned_manager': employees.filter(Employee.manager_id.is_not(None)).count(),
        'pending_leave': db.query(LeaveRequest).filter(LeaveRequest.organization_id == org, LeaveRequest.employee_id.in_(ids), LeaveRequest.status == 'pending').count(),
        'closed_attendance': db.query(AttendanceEntry).filter(AttendanceEntry.organization_id == org, AttendanceEntry.employee_id.in_(ids), AttendanceEntry.check_out.is_not(None)).count(),
    }



def staffing_report(db, user, department_id=None):
    from sqlalchemy import case
    org = user.organization_id
    if not org:
        raise HTTPException(403, 'Organization membership required')
    if department_id and not db.query(Department).filter_by(id=department_id, organization_id=org).first():
        raise HTTPException(404, 'Department not found')
    query = db.query(Department.name, func.count(Employee.id), func.sum(case((Employee.manager_id.is_not(None), 1), else_=0))).outerjoin(
        Employee, (Employee.department_id == Department.id) & (Employee.organization_id == org)
    ).filter(Department.organization_id == org)
    if department_id:
        query = query.filter(Department.id == department_id)
    rows = [{'department': name, 'employees': count, 'with_manager': managers or 0}
            for name, count, managers in query.group_by(Department.id, Department.name).order_by(Department.name).all()]
    if not department_id:
        unassigned = db.query(Employee).filter_by(organization_id=org, department_id=None)
        rows.append({'department': 'Unassigned', 'employees': unassigned.count(),
                     'with_manager': unassigned.filter(Employee.manager_id.is_not(None)).count()})
    for row in rows:
        row['without_manager'] = row['employees'] - row['with_manager']
    return {'items': rows}

def course_completion_report(db, user, department_id=None):
    from sqlalchemy import case, and_
    from app.models.models import TaskStatus
    org = user.organization_id
    if not org:
        raise HTTPException(403, 'Organization membership required')
    employees = db.query(Employee.id).filter(Employee.organization_id == org)
    if department_id:
        if not db.query(Department).filter_by(id=department_id, organization_id=org).first():
            raise HTTPException(404, 'Department not found')
        employees = employees.filter(Employee.department_id == department_id)
    join_condition = and_(TrainingAssignment.course_id == TrainingCourse.id,
                          TrainingAssignment.employee_id.in_(employees),
                          TrainingAssignment.status != TaskStatus.CANCELLED)
    rows = db.query(TrainingCourse.id, TrainingCourse.title, func.count(TrainingAssignment.id),
                    func.sum(case((TrainingAssignment.status == TaskStatus.COMPLETED, 1), else_=0)))\
        .outerjoin(TrainingAssignment, join_condition).filter(TrainingCourse.organization_id == org)\
        .group_by(TrainingCourse.id, TrainingCourse.title).order_by(TrainingCourse.title, TrainingCourse.id).all()
    return {'items': [{'course_id': str(cid), 'title': title, 'assigned': assigned, 'completed': completed or 0, 'remaining': assigned - (completed or 0)}
                      for cid, title, assigned, completed in rows]}
