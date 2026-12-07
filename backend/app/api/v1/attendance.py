from uuid import UUID
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.deps import get_current_user, require_manager_or_above
from app.db.session import get_db
from app.models.models import User
from app.schemas.attendance import LeaveInput, LeaveDecision
from app.services import attendance_service as service

router = APIRouter()

@router.get("/leave")
def leaves(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return service.leave_list(db, user)

@router.get("/balance")
def balance(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return service.balance(db, user)

@router.post("/leave", status_code=201)
def request_leave(data: LeaveInput, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return service.request_leave(db, user, data)

@router.patch("/leave/{request_id}/decision")
def decide(request_id: UUID, data: LeaveDecision, db: Session = Depends(get_db), user: User = Depends(require_manager_or_above)):
    return service.decide(db, user, request_id, data)

@router.patch("/leave/{request_id}/cancel")
def cancel(request_id: UUID, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return service.cancel(db, user, request_id)

@router.get("/records")
def records(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return service.attendance_list(db, user)

@router.post("/check-in")
def check_in(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return service.clock(db, user, "in")

@router.post("/check-out")
def check_out(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return service.clock(db, user, "out")
