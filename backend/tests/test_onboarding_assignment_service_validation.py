from unittest.mock import Mock, patch

import pytest
from fastapi import HTTPException

from app.services import onboarding_assignment_service as service


def test_require_org_rejects_missing_organization():
    with pytest.raises(HTTPException) as exc:
        service._require_org(None)
    assert exc.value.status_code == 400


@patch.object(service.repository, "get_employee", return_value=None)
def test_assign_template_returns_404_for_missing_employee(_employee):
    with pytest.raises(HTTPException) as exc:
        service.assign_template(Mock(), 1, 10, 20)
    assert exc.value.status_code == 404
    assert exc.value.detail == "Employee not found in this organization"


@patch.object(service.repository, "get_template", return_value=None)
@patch.object(service.repository, "get_employee", return_value=Mock())
def test_assign_template_returns_404_for_missing_template(_employee, _template):
    with pytest.raises(HTTPException) as exc:
        service.assign_template(Mock(), 1, 10, 20)
    assert exc.value.status_code == 404
    assert exc.value.detail == "Active onboarding template not found"


@patch.object(service.repository, "list_instances")
@patch.object(service.repository, "get_template")
@patch.object(service.repository, "get_employee", return_value=Mock())
def test_assign_template_rejects_existing_active_assignment(_employee, template, instances):
    template.return_value = Mock(is_active=True)
    instances.return_value = [Mock(status=service.OnboardingStatus.IN_PROGRESS)]

    with pytest.raises(HTTPException) as exc:
        service.assign_template(Mock(), 1, 10, 20)

    assert exc.value.status_code == 409


def test_instance_data_calculates_task_progress():
    completed = Mock()
    completed.status.value = "completed"
    pending = Mock()
    pending.status.value = "pending"
    instance = Mock(
        tasks=[completed, pending],
        id=1,
        employee_id=2,
        template_id=3,
        status=service.OnboardingStatus.IN_PROGRESS,
        started_at=None,
        completed_at=None,
    )

    result = service._instance_data(instance)

    assert result["progress_percentage"] == 50.0
    assert result["tasks"] == [completed, pending]
