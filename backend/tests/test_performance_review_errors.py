from types import SimpleNamespace
from uuid import uuid4

import pytest
from fastapi import HTTPException

from app.services import performance_service as service


class FakeQuery:
    def __init__(self, row=None):
        self.row = row

    def join(self, *args):
        return self

    def filter(self, *args):
        return self

    def first(self):
        return self.row


class FakeDB:
    def __init__(self, row=None):
        self.row = row

    def query(self, model):
        return FakeQuery(self.row)


def test_update_key_result_returns_404_when_missing():
    user = SimpleNamespace(organization_id=uuid4())
    with pytest.raises(HTTPException) as exc:
        service.update_key_result(FakeDB(), user, uuid4(), 50)
    assert exc.value.status_code == 404


def test_create_review_returns_404_when_cycle_missing(monkeypatch):
    employee = SimpleNamespace(id=uuid4(), manager_id=None)
    monkeypatch.setattr(service, "_assert_employee_scope", lambda *args: employee)
    user = SimpleNamespace(organization_id=uuid4())

    with pytest.raises(HTTPException) as exc:
        service.create_review(FakeDB(), user, uuid4(), employee.id)
    assert exc.value.status_code == 404


def test_submit_self_review_returns_404_when_review_missing(monkeypatch):
    monkeypatch.setattr(service, "_employee_for_user", lambda *args: None)
    user = SimpleNamespace(organization_id=uuid4())

    with pytest.raises(HTTPException) as exc:
        service.submit_self_review(FakeDB(), user, uuid4(), SimpleNamespace())
    assert exc.value.status_code == 404


def test_add_feedback_returns_404_when_review_missing():
    user = SimpleNamespace(organization_id=uuid4(), role=SimpleNamespace(value="HR_ADMIN"))
    with pytest.raises(HTTPException) as exc:
        service.add_feedback(FakeDB(), user, uuid4(), SimpleNamespace())
    assert exc.value.status_code == 404
