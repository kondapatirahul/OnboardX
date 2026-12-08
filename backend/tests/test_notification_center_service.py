from uuid import uuid4

import pytest
from fastapi import HTTPException

from app.services import notification_center_service as service


class FakeQuery:
    def __init__(self, row=None, count=0):
        self.row = row
        self.count_value = count
        self.updated = None
        self.deleted = None

    def filter_by(self, **kwargs):
        return self

    def filter(self, *args):
        return self

    def first(self):
        return self.row

    def update(self, values, **kwargs):
        self.updated = values
        return self.count_value

    def delete(self, **kwargs):
        self.deleted = self.count_value
        return self.count_value


class FakeDB:
    def __init__(self, query):
        self.query_result = query
        self.commits = 0

    def query(self, model):
        return self.query_result

    def commit(self):
        self.commits += 1


def test_owned_requires_organization_membership():
    user = type("User", (), {"organization_id": None})()

    with pytest.raises(HTTPException) as error:
        service.owned(object(), user)

    assert error.value.status_code == 403


def test_mark_notification_as_read():
    notification = type("Notification", (), {"is_read": False})()
    query = FakeQuery(row=notification)
    db = FakeDB(query)
    user = type("User", (), {"id": uuid4(), "organization_id": uuid4()})()

    result = service.mark(db, user, uuid4())

    assert notification.is_read is True
    assert result == {"updated": 1}
    assert db.commits == 1


def test_mark_unknown_notification_returns_404():
    query = FakeQuery(row=None)
    db = FakeDB(query)
    user = type("User", (), {"id": uuid4(), "organization_id": uuid4()})()

    with pytest.raises(HTTPException) as error:
        service.mark(db, user, uuid4())

    assert error.value.status_code == 404
    assert db.commits == 0


def test_clear_read_notifications():
    query = FakeQuery(count=3)
    db = FakeDB(query)
    user = type("User", (), {"id": uuid4(), "organization_id": uuid4()})()

    result = service.clear_read(db, user)

    assert result == {"deleted": 3}
    assert query.deleted == 3
    assert db.commits == 1


def test_set_notification_read_state():
    notification = type("Notification", (), {"id": uuid4(), "is_read": True})()
    query = FakeQuery(row=notification)
    db = FakeDB(query)
    user = type("User", (), {"id": uuid4(), "organization_id": uuid4()})()

    result = service.set_read_state(db, user, notification.id, False)

    assert result == {"id": notification.id, "is_read": False}
    assert notification.is_read is False
    assert db.commits == 1


def test_set_read_state_returns_404_for_unknown_notification():
    query = FakeQuery(row=None)
    db = FakeDB(query)
    user = type("User", (), {"id": uuid4(), "organization_id": uuid4()})()

    with pytest.raises(HTTPException) as error:
        service.set_read_state(db, user, uuid4(), True)

    assert error.value.status_code == 404
    assert db.commits == 0
