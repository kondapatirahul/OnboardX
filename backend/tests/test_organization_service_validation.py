from unittest.mock import Mock, patch

import pytest
from fastapi import HTTPException

from app.services import organization_service as service


def test_organization_rejects_user_without_membership():
    with pytest.raises(HTTPException) as exc:
        service.organization(Mock(), Mock(organization_id=None))
    assert exc.value.status_code == 403


def test_organization_returns_404_when_not_found():
    db = Mock()
    db.query.return_value.filter_by.return_value.first.return_value = None

    with pytest.raises(HTTPException) as exc:
        service.organization(db, Mock(organization_id=10))

    assert exc.value.status_code == 404
    assert exc.value.detail == "Organization not found"


def test_overview_returns_basic_organization_details():
    org = Mock()
    org.name = "OnboardX"
    org.is_active = True
    org.created_at = None

    db = Mock()
    db.query.return_value.filter_by.return_value.first.return_value = org
    user = Mock(organization_id=10)
    user.role.value = "EMPLOYEE"

    result = service.overview(db, user)

    assert result == {
        "name": "OnboardX",
        "active": True,
        "created_at": None,
    }


@patch.object(service, "overview", return_value={"name": "New Name"})
@patch.object(service, "organization")
def test_rename_updates_name_and_records_audit(_organization, _overview):
    org = Mock()
    org.id = 10
    org.name = "Old Name"
    _organization.return_value = org

    db = Mock()
    user = Mock(id=5)
    data = Mock()
    data.name = "New Name"

    result = service.rename(db, user, data)

    assert org.name == "New Name"
    db.add.assert_called_once()
    db.commit.assert_called_once()
    assert result == {"name": "New Name"}
