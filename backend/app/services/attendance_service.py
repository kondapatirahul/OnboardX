from datetime import datetime, date, timedelta
from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from app.models.models import Employee, User, LeaveRequest, AttendanceEntry

LIMITS = {"annual": 20, "sick": 10}
HR = ("HR_ADMIN", "SUPER_ADMIN")


def actor(db, user, lock=False):
    query = db.query(Employee).filter(Employee.user_id == user.id, Employee.organization_id == user.organization_id)
    employee = (query.with_for_update() if lock else query).first()
    if not employee:
        raise HTTPException(403, "Employee profile required")
    return employee


def scoped(db, user, model):
    query = db.query(model, User.full_name).join(Employee, Employee.id == model.employee_id).join(User, User.id == Employee.user_id).filter(model.organization_id == user.organization_id, Employee.organization_id == user.organization_id)
    if user.role.value in HR:
        return query
    employee = actor(db, user)
    if user.role.value == "MANAGER":
        return query.filter((Employee.id == employee.id) | (Employee.manager_id == employee.id))
    return query.filter(Employee.id == employee.id)


def serialize(row, name):
    return {**{column.name: getattr(row, column.name) for column in row.__table__.columns}, "employee_name": name}


def leave_list(db, user):
    return [serialize(row, name) for row, name in scoped(db, user, LeaveRequest).order_by(LeaveRequest.created_at.desc()).limit(500).all()]


def balance_for(db, employee, year):
    rows = db.query(LeaveRequest).filter(LeaveRequest.employee_id == employee.id, LeaveRequest.organization_id == employee.organization_id, LeaveRequest.start_day >= f"{year}-01-01", LeaveRequest.end_day <= f"{year}-12-31", LeaveRequest.status.in_(["pending", "approved"])).all()
    return {kind: {"allowance": limit, "reserved": sum(r.days for r in rows if r.category == kind), "remaining": limit - sum(r.days for r in rows if r.category == kind)} for kind, limit in LIMITS.items()}


def balance(db, user):
    return balance_for(db, actor(db, user), date.today().year)


def request_leave(db, user, data):
    employee = actor(db, user, lock=True)
    if data.start_day > data.end_day or data.start_day.year != data.end_day.year:
        raise HTTPException(422, "Choose an ordered date range within one calendar year")
    if data.start_day < date.today():
        raise HTTPException(422, "Leave cannot start in the past")
    span = (data.end_day - data.start_day).days + 1
    days = sum((data.start_day + timedelta(days=i)).weekday() < 5 for i in range(span))
    if not days:
        raise HTTPException(422, "Select at least one weekday")
    start, end = data.start_day.isoformat(), data.end_day.isoformat()
    overlap = db.query(LeaveRequest).filter(LeaveRequest.employee_id == employee.id, LeaveRequest.status.in_(["pending", "approved"]), LeaveRequest.start_day <= end, LeaveRequest.end_day >= start).first()
    if overlap:
        raise HTTPException(409, "An active request overlaps these dates")
    if data.category in LIMITS and days > balance_for(db, employee, data.start_day.year)[data.category]["remaining"]:
        raise HTTPException(422, "Insufficient leave balance")
    row = LeaveRequest(organization_id=user.organization_id, employee_id=employee.id, category=data.category, start_day=start, end_day=end, days=days, reason=data.reason.strip())
    db.add(row)
    db.commit()
    db.refresh(row)
    return serialize(row, user.full_name)


def decide(db, user, request_id, data):
    row = db.query(LeaveRequest).filter(LeaveRequest.id == request_id, LeaveRequest.organization_id == user.organization_id).with_for_update().first()
    if not row:
        raise HTTPException(404, "Request not found")
    employee = db.query(Employee).filter(Employee.id == row.employee_id, Employee.organization_id == user.organization_id).first()
    if not employee or employee.user_id == user.id:
        raise HTTPException(403, "Cannot decide your own request")
    if user.role.value not in HR and (user.role.value != "MANAGER" or employee.manager_id != actor(db, user).id):
        raise HTTPException(403, "Only HR or the direct manager may decide")
    if row.status != "pending":
        raise HTTPException(409, "Request already resolved")
    row.status, row.decision_note, row.decided_by = data.status, data.note, user.id
    db.commit()
    return {"status": row.status}


def cancel(db, user, request_id):
    employee = actor(db, user)
    row = db.query(LeaveRequest).filter(LeaveRequest.id == request_id, LeaveRequest.organization_id == user.organization_id, LeaveRequest.employee_id == employee.id).with_for_update().first()
    if not row:
        raise HTTPException(404, "Request not found")
    if row.status != "pending":
        raise HTTPException(409, "Only pending requests may be cancelled")
    row.status = "cancelled"
    db.commit()
    return {"status": row.status}


def attendance_list(db, user):
    result = []
    for row, name in scoped(db, user, AttendanceEntry).order_by(AttendanceEntry.check_in.desc()).limit(500).all():
        result.append({**serialize(row, name), "minutes": int((row.check_out - row.check_in).total_seconds() / 60) if row.check_out else None})
    return result


def clock(db, user, action):
    employee = actor(db, user, lock=True)
    now = datetime.utcnow()
    day = (now + timedelta(hours=5, minutes=30)).date().isoformat()
    open_entry = db.query(AttendanceEntry).filter(AttendanceEntry.employee_id == employee.id, AttendanceEntry.check_out.is_(None)).first()
    if action == "out":
        if not open_entry:
            raise HTTPException(409, "No open attendance session")
        open_entry.check_out = now
        row = open_entry
    else:
        if open_entry:
            raise HTTPException(409, "Check out of your open session first")
        row = AttendanceEntry(organization_id=user.organization_id, employee_id=employee.id, work_day=day, check_in=now)
        db.add(row)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Attendance already recorded for this day")
    db.refresh(row)
    return serialize(row, user.full_name)
