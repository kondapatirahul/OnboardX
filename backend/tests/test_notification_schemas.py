from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.models.models import NotificationType
from app.schemas.notifications import AnnouncementInput, InboxFilter, ReadState


def test_announcement_trims_title_and_message():
    result = AnnouncementInput(title="  Team update  ", message="  Welcome  ")

    assert result.title == "Team update"
    assert result.message == "Welcome"


def test_announcement_rejects_blank_title():
    with pytest.raises(ValidationError):
        AnnouncementInput(title="   ", message="Welcome")


def test_announcement_rejects_blank_message():
    with pytest.raises(ValidationError):
        AnnouncementInput(title="Update", message="   ")


def test_announcement_defaults_to_all_members_false_and_empty_recipients():
    result = AnnouncementInput(title="Update", message="Welcome")

    assert result.all_members is False
    assert result.recipient_ids == []


def test_announcement_accepts_uuid_recipients():
    recipient_id = uuid4()
    result = AnnouncementInput(
        title="Update",
        message="Welcome",
        recipient_ids=[recipient_id],
    )

    assert result.recipient_ids == [recipient_id]


def test_inbox_filter_accepts_supported_days():
    for days in ("7", "30", "90"):
        assert InboxFilter(days=days).days == days


def test_inbox_filter_rejects_unsupported_days():
    with pytest.raises(ValidationError):
        InboxFilter(days="14")


def test_inbox_filter_accepts_notification_category():
    category = list(NotificationType)[0]

    assert InboxFilter(category=category).category == category


def test_inbox_filter_rejects_search_longer_than_limit():
    with pytest.raises(ValidationError):
        InboxFilter(search="x" * 121)


def test_read_state_accepts_boolean_value():
    assert ReadState(is_read=True).is_read is True
    assert ReadState(is_read=False).is_read is False
