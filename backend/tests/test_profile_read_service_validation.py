from unittest.mock import Mock, patch

import pytest
from fastapi import HTTPException

from app.services import profile_read_service as service


def test_get_my_profile_rejects_user_without_organization():
    user = Mock(id=1, organization_id=None)

    with pytest.raises(HTTPException) as exc:
        service.get_my_profile(Mock(), user)

    assert exc.value.status_code == 400
    assert exc.value.detail == "User is not associated with an organization"


@patch.object(service, "get_profile_record", return_value=None)
def test_get_my_profile_returns_404_when_profile_missing(_get_profile):
    user = Mock(id=1, organization_id=10)

    with pytest.raises(HTTPException) as exc:
        service.get_my_profile(Mock(), user)

    assert exc.value.status_code == 404
    assert exc.value.detail == "Employee profile not found"


@patch.object(service, "get_profile_record")
def test_get_my_profile_returns_serialized_profile(get_profile):
    employee = Mock(
        employee_id="EMP-101",
        designation="Developer",
        department_id=2,
        manager_id=3,
        joining_date=None,
        status="ACTIVE",
        created_at=None,
        updated_at=None,
    )
    user_record = Mock(
        id=1,
        full_name="Mahima",
        email="mahima@example.com",
        role="EMPLOYEE",
        is_active=True,
    )
    get_profile.return_value = (employee, user_record, "Engineering", "Manager")

    result = service.get_my_profile(Mock(), Mock(id=1, organization_id=10))

    assert result["employee_id"] == "EMP-101"
    assert result["full_name"] == "Mahima"
    assert result["department_name"] == "Engineering"
    assert result["manager_name"] == "Manager"
    assert result["account_active"] is True
    get_profile.assert_called_once()
