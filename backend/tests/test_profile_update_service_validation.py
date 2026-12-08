from unittest.mock import Mock, patch

import pytest
from fastapi import HTTPException

from app.services import profile_update_service as service


def test_update_rejects_user_without_organization():
    user = Mock(id=1, organization_id=None)

    with pytest.raises(HTTPException) as exc:
        service.update_my_profile(Mock(), user, Mock())

    assert exc.value.status_code == 400


@patch.object(service, "get_profile_record", return_value=None)
def test_update_returns_404_when_profile_missing(_get_profile):
    user = Mock(id=1, organization_id=10)

    with pytest.raises(HTTPException) as exc:
        service.update_my_profile(Mock(), user, Mock())

    assert exc.value.status_code == 404


@patch.object(service, "get_my_profile", return_value={"full_name": "Mahima"})
@patch.object(service, "get_profile_record", return_value=(Mock(), Mock(), None, None))
def test_update_changes_name_and_returns_profile(_get_record, _get_profile):
    db = Mock()
    user = Mock(id=1, organization_id=10, full_name="Old Name")
    data = Mock()
    data.model_dump.return_value = {"full_name": "Mahima"}

    result = service.update_my_profile(db, user, data)

    assert user.full_name == "Mahima"
    assert result == {"full_name": "Mahima"}
    db.commit.assert_called_once()
    db.refresh.assert_called_once_with(user)


@patch.object(service, "get_profile_record", return_value=(Mock(), Mock(), None, None))
def test_update_rolls_back_when_commit_fails(_get_record):
    db = Mock()
    db.commit.side_effect = RuntimeError("database failure")
    user = Mock(id=1, organization_id=10)
    data = Mock()
    data.model_dump.return_value = {"full_name": "Mahima"}

    with pytest.raises(RuntimeError, match="database failure"):
        service.update_my_profile(db, user, data)

    db.rollback.assert_called_once()
