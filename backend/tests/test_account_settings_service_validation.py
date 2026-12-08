from unittest.mock import Mock, patch

import pytest
from fastapi import HTTPException

from app.services import account_settings_service as service


def test_account_returns_user_details():
    user = Mock(
        full_name="Mahima",
        email="mahima@example.com",
        is_active=True,
    )
    user.role.value = "EMPLOYEE"

    assert service.account(user) == {
        "full_name": "Mahima",
        "email": "mahima@example.com",
        "role": "EMPLOYEE",
        "active": True,
    }


def test_change_password_rejects_unavailable_account():
    db = Mock()
    db.query.return_value.filter_by.return_value.with_for_update.return_value.first.return_value = None

    with pytest.raises(HTTPException) as exc:
        service.change_password(db, Mock(id=1), Mock())

    assert exc.value.status_code == 401
    assert exc.value.detail == "Account unavailable"


@patch.object(service, "verify_password", return_value=False)
def test_change_password_rejects_incorrect_current_password(_verify):
    row = Mock(hashed_password="existing-hash")
    db = Mock()
    db.query.return_value.filter_by.return_value.with_for_update.return_value.first.return_value = row
    data = Mock(current_password="wrong", new_password="new-password")

    with pytest.raises(HTTPException) as exc:
        service.change_password(db, Mock(id=1), data)

    assert exc.value.status_code == 400
    assert exc.value.detail == "Current password is incorrect"
    db.commit.assert_not_called()


@patch.object(service, "hash_password", return_value="new-hash")
@patch.object(service, "verify_password", return_value=True)
def test_change_password_updates_hash_and_commits(_verify, _hash):
    row = Mock(id=1, organization_id=2, hashed_password="old-hash")
    db = Mock()
    db.query.return_value.filter_by.return_value.with_for_update.return_value.first.return_value = row
    data = Mock(current_password="old-password", new_password="new-password")

    result = service.change_password(db, Mock(id=1), data)

    assert result == {"message": "Password changed successfully"}
    assert row.hashed_password == "new-hash"
    db.add.assert_called_once()
    db.commit.assert_called_once()
