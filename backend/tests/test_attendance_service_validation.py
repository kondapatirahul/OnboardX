from datetime import date, timedelta
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from fastapi import HTTPException

from app.services import attendance_service as service


def test_actor_requires_employee_profile():
    db = Mock()
    db.query.return_value.filter.return_value.first.return_value = None
    user = SimpleNamespace(id=1, organization_id=1)
    with pytest.raises(HTTPException) as exc:
        service.actor(db, user)
    assert exc.value.status_code == 403


def test_request_leave_rejects_reversed_dates(monkeypatch):
    employee = SimpleNamespace(id=1, organization_id=1)
    monkeypatch.setattr(service, "actor", Mock(return_value=employee))
    start = date.today() + timedelta(days=5)
    data = SimpleNamespace(start_day=start, end_day=start - timedelta(days=1))
    with pytest.raises(HTTPException) as exc:
        service.request_leave(Mock(), SimpleNamespace(organization_id=1), data)
    assert exc.value.status_code == 422


def test_request_leave_rejects_past_dates(monkeypatch):
    employee = SimpleNamespace(id=1, organization_id=1)
    monkeypatch.setattr(service, "actor", Mock(return_value=employee))
    past = date.today() - timedelta(days=2)
    data = SimpleNamespace(start_day=past, end_day=past, category="annual", reason="Leave")
    with pytest.raises(HTTPException) as exc:
        service.request_leave(Mock(), SimpleNamespace(organization_id=1), data)
    assert exc.value.status_code == 422


def test_decide_returns_404_for_missing_request():
    db = Mock()
    db.query.return_value.filter.return_value.with_for_update.return_value.first.return_value = None
    user = SimpleNamespace(id=1, organization_id=1)
    with pytest.raises(HTTPException) as exc:
        service.decide(db, user, 99, None)
    assert exc.value.status_code == 404


def test_cancel_returns_404_for_missing_request(monkeypatch):
    monkeypatch.setattr(service, "actor", Mock(return_value=SimpleNamespace(id=1)))
    db = Mock()
    db.query.return_value.filter.return_value.with_for_update.return_value.first.return_value = None
    user = SimpleNamespace(id=1, organization_id=1)
    with pytest.raises(HTTPException) as exc:
        service.cancel(db, user, 99)
    assert exc.value.status_code == 404
