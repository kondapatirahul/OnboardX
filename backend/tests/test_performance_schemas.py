from datetime import datetime, timedelta
from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.schemas.performance import (
    KeyResultInput, GoalCreate, GoalUpdate, CycleCreate,
    SelfReviewInput, ManagerReviewInput, FeedbackCreate,
    ImprovementPlanCreate,
)


def test_key_result_rejects_equal_start_and_target():
    with pytest.raises(ValidationError):
        KeyResultInput(title="Revenue", start_value=10, target_value=10)


def test_key_result_rejects_non_positive_weight():
    with pytest.raises(ValidationError):
        KeyResultInput(title="Revenue", weight=0)


def test_key_result_accepts_valid_values():
    result = KeyResultInput(title="Revenue", start_value=10, target_value=100, current_value=40)
    assert result.current_value == 40


def test_goal_create_defaults_to_empty_key_results():
    result = GoalCreate(owner_id=uuid4(), title="Improve delivery")
    assert result.key_results == []


def test_goal_create_rejects_more_than_twenty_key_results():
    with pytest.raises(ValidationError):
        GoalCreate(
            owner_id=uuid4(),
            title="Improve delivery",
            key_results=[KeyResultInput(title=f"Result {i}") for i in range(21)],
        )


def test_goal_update_rejects_progress_outside_range():
    with pytest.raises(ValidationError):
        GoalUpdate(progress=101)


def test_cycle_create_rejects_end_before_start():
    start = datetime(2026, 1, 1)
    with pytest.raises(ValidationError):
        CycleCreate(name="Annual review", starts_at=start, ends_at=start)


def test_cycle_create_accepts_valid_date_window():
    start = datetime(2026, 1, 1)
    result = CycleCreate(name="Annual review", starts_at=start, ends_at=start + timedelta(days=90))
    assert result.ends_at > result.starts_at


@pytest.mark.parametrize("rating", [0, 5.1])
def test_self_review_rejects_rating_outside_range(rating):
    with pytest.raises(ValidationError):
        SelfReviewInput(self_rating=rating, self_summary="A sufficiently detailed review")


def test_self_review_rejects_short_summary():
    with pytest.raises(ValidationError):
        SelfReviewInput(self_rating=4, self_summary="Too short")


def test_manager_review_rejects_rating_outside_range():
    with pytest.raises(ValidationError):
        ManagerReviewInput(manager_rating=6, manager_summary="A sufficiently detailed review")


def test_feedback_rejects_rating_outside_range():
    with pytest.raises(ValidationError):
        FeedbackCreate(rating=0)


def test_feedback_defaults_to_peer_and_not_anonymous():
    result = FeedbackCreate()
    assert result.feedback_type == "peer"
    assert result.is_anonymous is False


def test_improvement_plan_rejects_invalid_date_window():
    start = datetime(2026, 4, 1)
    with pytest.raises(ValidationError):
        ImprovementPlanCreate(
            employee_id=uuid4(),
            title="Performance support",
            objectives="Improve delivery quality",
            starts_at=start,
            ends_at=start,
        )


def test_improvement_plan_accepts_valid_date_window():
    start = datetime(2026, 4, 1)
    result = ImprovementPlanCreate(
        employee_id=uuid4(),
        title="Performance support",
        objectives="Improve delivery quality",
        starts_at=start,
        ends_at=start + timedelta(days=30),
    )
    assert result.ends_at > result.starts_at
