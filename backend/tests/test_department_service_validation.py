from unittest.mock import Mock

import pytest
from fastapi import HTTPException

from app.services import department_service as service


def test_list_departments_requires_organization():
    with pytest.raises(HTTPException) as exc:
        service.list_departments(None, None)
    assert exc.value.status_code == 400


def test_create_department_rejects_duplicate(monkeypatch):
    monkeypatch.setattr(service.repository, "get_department_by_name", Mock(return_value=Mock()))
    with pytest.raises(HTTPException) as exc:
        service.create_department(Mock(), 1, Mock(name="Engineering"))
    assert exc.value.status_code == 409


def test_update_department_returns_404_when_missing(monkeypatch):
    monkeypatch.setattr(service.repository, "get_department", Mock(return_value=None))
    with pytest.raises(HTTPException) as exc:
        service.update_department(Mock(), 1, 10, Mock(name="Engineering"))
    assert exc.value.status_code == 404


def test_delete_department_rejects_assigned_employees(monkeypatch):
    department = Mock()
    monkeypatch.setattr(service.repository, "get_department", Mock(return_value=department))
    monkeypatch.setattr(service.repository, "count_department_employees", Mock(return_value=2))
    with pytest.raises(HTTPException) as exc:
        service.delete_department(Mock(), 1, 10)
    assert exc.value.status_code == 409


def test_delete_department_returns_404_when_missing(monkeypatch):
    monkeypatch.setattr(service.repository, "get_department", Mock(return_value=None))
    with pytest.raises(HTTPException) as exc:
        service.delete_department(Mock(), 1, 10)
    assert exc.value.status_code == 404
