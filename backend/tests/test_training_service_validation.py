from unittest.mock import Mock

import pytest
from fastapi import HTTPException

from app.services import training_service as service


def test_update_course_returns_404_when_missing():
    db = Mock()
    db.query.return_value.filter_by.return_value.first.return_value = None
    with pytest.raises(HTTPException) as exc:
        service.update_course(db, 1, 10, None)
    assert exc.value.status_code == 404


def test_replace_lessons_returns_404_when_course_missing():
    db = Mock()
    db.query.return_value.filter_by.return_value.first.return_value = None
    with pytest.raises(HTTPException) as exc:
        service.replace_lessons(db, 1, 10, [])
    assert exc.value.status_code == 404


def test_assign_course_returns_404_when_course_missing():
    db = Mock()
    db.query.return_value.filter_by.return_value.first.return_value = None
    with pytest.raises(HTTPException) as exc:
        service.assign_course(db, 1, 10, [20], 30, None)
    assert exc.value.status_code == 404


def test_assign_course_rejects_unpublished_course():
    course = Mock(published=False)
    db = Mock()
    db.query.return_value.filter_by.return_value.first.return_value = course
    with pytest.raises(HTTPException) as exc:
        service.assign_course(db, 1, 10, [20], 30, None)
    assert exc.value.status_code == 409


def test_get_learning_item_returns_404_when_missing():
    db = Mock()
    db.query.return_value.join.return_value.options.return_value.filter.return_value.first.return_value = None
    user = Mock()
    user.organization_id = 1
    with pytest.raises(HTTPException) as exc:
        service.get_learning_item(db, user, 99)
    assert exc.value.status_code == 404
