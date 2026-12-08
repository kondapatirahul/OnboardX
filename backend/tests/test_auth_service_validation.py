from unittest.mock import Mock, patch

import pytest
from fastapi import HTTPException

from app.services import auth_service as service


def test_slugify_generates_valid_organization_slug():
    result = service._slugify("My Test Organization")
    assert result.startswith("my-test-organization-")
    assert len(result.split("-")[-1]) == 8


def test_resolve_organization_rejects_invalid_code():
    db = Mock()
    db.query.return_value.filter.return_value.first.return_value = None

    with pytest.raises(HTTPException) as exc:
        service.resolve_organization(db, " invalid ")

    assert exc.value.status_code == 404


def test_resolve_organization_rejects_inactive_organization():
    organization = Mock(is_active=False)
    db = Mock()
    db.query.return_value.filter.return_value.first.return_value = organization

    with pytest.raises(HTTPException) as exc:
        service.resolve_organization(db, "company")

    assert exc.value.status_code == 404


@patch.object(service, "verify_password", return_value=False)
def test_authenticate_user_rejects_incorrect_password(_verify):
    user = Mock(hashed_password="stored-hash")
    db = Mock()
    db.query.return_value.filter.return_value.first.return_value = user

    with pytest.raises(HTTPException) as exc:
        service.authenticate_user(db, "USER@EXAMPLE.COM", "wrong")

    assert exc.value.status_code == 401


@patch.object(service, "create_access_token", return_value="test-token")
def test_build_token_response_returns_expected_fields(_token):
    user = Mock()
    user.id = 10
    user.email = "user@example.com"
    user.full_name = "Mahima"
    user.role.value = "EMPLOYEE"
    user.is_active = True
    user.organization_id = 20

    result = service.build_token_response(user)

    assert result["access_token"] == "test-token"
    assert result["token_type"] == "bearer"
    assert result["user"]["id"] == "10"
    assert result["user"]["organization_id"] == "20"
    assert result["user"]["role"] == "EMPLOYEE"
