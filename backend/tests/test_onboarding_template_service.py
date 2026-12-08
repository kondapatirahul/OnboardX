from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from fastapi import HTTPException

from app.services import onboarding_template_service as service


def test_list_templates_requires_organization():
    with pytest.raises(HTTPException) as exc:
        service.list_templates(None, None)
    assert exc.value.status_code == 400


def test_update_template_requires_organization():
    with pytest.raises(HTTPException) as exc:
        service.update_template(None, None, 1, None)
    assert exc.value.status_code == 400


def test_update_template_returns_404_when_missing(monkeypatch):
    monkeypatch.setattr(service.repository, "get_template", Mock(return_value=None))
    with pytest.raises(HTTPException) as exc:
        service.update_template(Mock(), 1, 10, None)
    assert exc.value.status_code == 404


def test_list_templates_returns_items_and_total(monkeypatch):
    template = SimpleNamespace(
        id=1, name="Starter", description="Intro",
        is_active=True, stages=[], created_at=None
    )
    monkeypatch.setattr(service.repository, "list_templates", Mock(return_value=[template]))
    result = service.list_templates(Mock(), 1)
    assert result["total"] == 1
    assert result["items"][0]["name"] == "Starter"
