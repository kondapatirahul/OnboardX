from datetime import datetime, timedelta
from types import SimpleNamespace
from uuid import uuid4

import pytest
from fastapi import HTTPException

from app.services import performance_service as service


class FakeQuery:
    def __init__(self, row=None):
        self.row = row

    def filter(self, *args):
        return self

    def first(self):
        return self.row


class FakeDB:
    def __init__(self, row=None):
        self.row = row

    def query(self, model):
        return FakeQuery(self.row)


def test_update_goal_returns_404_when_goal_missing():
    user = SimpleNamespace(organization_id=uuid4())
    with pytest.raises(HTTPException) as exc:
        service.update_goal(FakeDB(), user, uuid4(), SimpleNamespace())
    assert exc.value.status_code == 404


def test_assert_employee_scope_returns_404_when_employee_missing():
    user = SimpleNamespace(
        organization_id=uuid4(),
        role=SimpleNamespace(value="HR_ADMIN"),
    )
    with pytest.raises(HTTPException) as exc:
        service._assert_employee_scope(FakeDB(), user, uuid4())
    assert exc.value.status_code == 404


def test_create_goal_rejects_due_date_before_start(monkeypatch):
    monkeypatch.setattr(service, "_assert_employee_scope", lambda *args: None)
    start = datetime(2026, 5, 10)
    data = SimpleNamespace(
        owner_id=uuid4(),
        start_date=start,
        due_date=start - timedelta(days=1),
    )
    user = SimpleNamespace(organization_id=uuid4(), id=uuid4())

    with pytest.raises(HTTPException) as exc:
        service.create_goal(FakeDB(), user, data)
    assert exc.value.status_code == 422


def test_create_improvement_plan_rejects_invalid_date_window(monkeypatch):
    monkeypatch.setattr(service, "_assert_employee_scope", lambda *args: None)
    start = datetime(2026, 5, 10)
    data = SimpleNamespace(
        employee_id=uuid4(),
        starts_at=start,
        ends_at=start - timedelta(days=1),
    )
    user = SimpleNamespace(organization_id=uuid4(), id=uuid4())

    with pytest.raises(HTTPException) as exc:
        service.create_improvement_plan(FakeDB(), user, data)
    assert exc.value.status_code == 422
