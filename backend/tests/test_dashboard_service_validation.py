from unittest.mock import Mock, call

from app.services.dashboard_service import (
    get_dashboard_stats,
    get_department_summary,
)


def test_dashboard_stats_returns_zero_values_when_no_records():
    db = Mock()
    db.query.return_value.filter.return_value.scalar.return_value = 0

    result = get_dashboard_stats(db, 1)

    assert result == {
        "total_employees": 0,
        "active_onboarding": 0,
        "pending_approvals": 0,
        "completed_onboarding": 0,
        "completion_percentage": 0.0,
    }


def test_dashboard_stats_calculates_completion_percentage():
    db = Mock()
    db.query.return_value.filter.return_value.scalar.side_effect = [
        20, 4, 10, 6, 3
    ]

    result = get_dashboard_stats(db, 1)

    assert result["total_employees"] == 20
    assert result["active_onboarding"] == 4
    assert result["pending_approvals"] == 3
    assert result["completed_onboarding"] == 6
    assert result["completion_percentage"] == 60.0


def test_department_summary_formats_department_rows():
    db = Mock()
    db.query.return_value.outerjoin.return_value.filter.return_value.group_by.return_value.order_by.return_value.all.return_value = [
        (1, "Engineering", 5),
        (2, "Human Resources", 2),
    ]

    result = get_department_summary(db, 1)

    assert result == [
        {
            "department_id": "1",
            "department_name": "Engineering",
            "employee_count": 5,
        },
        {
            "department_id": "2",
            "department_name": "Human Resources",
            "employee_count": 2,
        },
    ]
