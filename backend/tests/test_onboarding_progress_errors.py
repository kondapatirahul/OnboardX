from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from fastapi import HTTPException

from app.models.models import OnboardingStatus, TaskStatus
from app.services import onboarding_progress_service as service


def test_update_instance_requires_organization():
    with pytest.raises(HTTPException) as exc:
        service.update_instance_status(None, None, 1, OnboardingStatus.IN_PROGRESS)
    assert exc.value.status_code == 400


def test_update_instance_returns_404_when_missing(monkeypatch):
    monkeypatch.setattr(service.repository, "get_instance", Mock(return_value=None))
    with pytest.raises(HTTPException) as exc:
        service.update_instance_status(Mock(), 1, 10, OnboardingStatus.IN_PROGRESS)
    assert exc.value.status_code == 404


def test_update_task_returns_404_when_missing(monkeypatch):
    monkeypatch.setattr(service.repository, "get_task", Mock(return_value=None))
    with pytest.raises(HTTPException) as exc:
        service.update_task_status(Mock(), 1, 10, 20, TaskStatus.COMPLETED)
    assert exc.value.status_code == 404


def test_cancelled_task_cannot_be_updated(monkeypatch):
    task = SimpleNamespace(status=TaskStatus.CANCELLED)
    monkeypatch.setattr(service.repository, "get_task", Mock(return_value=task))
    with pytest.raises(HTTPException) as exc:
        service.update_task_status(Mock(), 1, 10, 20, TaskStatus.COMPLETED)
    assert exc.value.status_code == 409
