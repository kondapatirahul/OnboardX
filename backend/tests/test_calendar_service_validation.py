from unittest.mock import Mock

import pytest
from fastapi import HTTPException

from app.services import calendar_service as service


def test_org_id_rejects_user_without_organization():
    user = Mock(organization_id=None)

    with pytest.raises(HTTPException) as exc:
        service.org_id(user)

    assert exc.value.status_code == 403
    assert exc.value.detail == "Organization membership required"


def test_save_event_returns_404_when_event_missing():
    db = Mock()
    db.query.return_value.filter_by.return_value.first.return_value = None
    user = Mock(organization_id=1)

    with pytest.raises(HTTPException) as exc:
        service.save_event(db, user, Mock(), event_id=99)

    assert exc.value.status_code == 404
    assert exc.value.detail == "Event not found"


def test_delete_event_returns_404_when_event_missing():
    db = Mock()
    db.query.return_value.filter_by.return_value.first.return_value = None
    user = Mock(organization_id=1)

    with pytest.raises(HTTPException) as exc:
        service.delete_event(db, user, 99)

    assert exc.value.status_code == 404
    assert exc.value.detail == "Event not found"
