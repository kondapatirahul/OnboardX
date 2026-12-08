from types import SimpleNamespace
from uuid import uuid4

import pytest
from fastapi import HTTPException

from app.services import reports_service as service


@pytest.mark.parametrize(
    "report_function",
    [
        service.report,
        service.workforce_summary,
        service.staffing_report,
        service.course_completion_report,
    ],
)
def test_reports_require_organization_membership(report_function):
    user = SimpleNamespace(organization_id=None)

    with pytest.raises(HTTPException) as exc:
        report_function(None, user)

    assert exc.value.status_code == 403
    assert exc.value.detail == "Organization membership required"


def test_label_returns_enum_value():
    value = SimpleNamespace(value="active")
    assert service.label(value) == "active"


def test_label_returns_string_unchanged():
    assert service.label("completed") == "completed"


def test_label_uses_unspecified_for_empty_value():
    assert service.label(None) == "Unspecified"
