from unittest.mock import Mock
from uuid import uuid4

import pytest
from fastapi import HTTPException

from app.services import employee_service as service


def test_list_employees_requires_organization():
    with pytest.raises(HTTPException) as exc:
        service.list_employees(None, None)
    assert exc.value.status_code == 400


def test_get_employee_returns_404(monkeypatch):
    monkeypatch.setattr(service.repository, "get_employee", Mock(return_value=None))
    with pytest.raises(HTTPException) as exc:
        service.get_employee(Mock(), 1, uuid4())
    assert exc.value.status_code == 404


def test_create_employee_rejects_duplicate_employee_id(monkeypatch):
    monkeypatch.setattr(service.repository, "get_by_employee_id", Mock(return_value=Mock()))
    with pytest.raises(HTTPException) as exc:
        service.create_employee(Mock(), 1, Mock(employee_id="EMP001"))
    assert exc.value.status_code == 409


def test_create_employee_rejects_duplicate_email(monkeypatch):
    monkeypatch.setattr(service.repository, "get_by_employee_id", Mock(return_value=None))
    monkeypatch.setattr(service.repository, "get_by_email", Mock(return_value=Mock()))
    with pytest.raises(HTTPException) as exc:
        service.create_employee(Mock(), 1, Mock(employee_id="EMP002", email="test@example.com"))
    assert exc.value.status_code == 409


def test_deactivate_employee_returns_404(monkeypatch):
    monkeypatch.setattr(service.repository, "get_employee", Mock(return_value=None))
    with pytest.raises(HTTPException) as exc:
        service.deactivate_employee(Mock(), 1, uuid4())
    assert exc.value.status_code == 404
