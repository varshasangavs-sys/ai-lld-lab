import pytest
from datetime import datetime, timezone
from uuid import uuid4
from ai_lld_lab.booking.domain import Slot


def test_slot_creation():
    slot = Slot(
        resource_id=uuid4(),
        start_time=datetime(2026, 12, 18, 10, 0, tzinfo=timezone.utc),
        end_time=datetime(2026, 12, 18, 10, 30, tzinfo=timezone.utc),
    )
    assert slot.is_available is True
    assert slot.version == 1
    assert slot.resource_id is not None


def test_slot_book_marks_unavailable():
    slot = Slot(
        resource_id=uuid4(),
        start_time=datetime(2026, 12, 18, 10, 0, tzinfo=timezone.utc),
        end_time=datetime(2026, 12, 18, 10, 30, tzinfo=timezone.utc),
    )
    slot.book()
    assert slot.is_available is False
    assert slot.version == 2


def test_slot_release_marks_available():
    slot = Slot(
        resource_id=uuid4(),
        start_time=datetime(2026, 12, 18, 10, 0, tzinfo=timezone.utc),
        end_time=datetime(2026, 12, 18, 10, 30, tzinfo=timezone.utc),
    )
    slot.book()
    slot.release()
    assert slot.is_available is True
    assert slot.version == 3


def test_slot_rejects_past_end_time():
    with pytest.raises(ValueError, match="Start time must be before end time"):
        Slot(
            resource_id=uuid4(),
            start_time=datetime(2026, 12, 18, 10, 30, tzinfo=timezone.utc),
            end_time=datetime(2026, 12, 18, 10, 0, tzinfo=timezone.utc),
        )


def test_slot_double_book_raises():
    slot = Slot(
        resource_id=uuid4(),
        start_time=datetime(2026, 12, 18, 10, 0, tzinfo=timezone.utc),
        end_time=datetime(2026, 12, 18, 10, 30, tzinfo=timezone.utc),
    )
    slot.book()
    with pytest.raises(ValueError, match="Slot is not available for booking"):
        slot.book()
from uuid import uuid4

import pytest
from datetime import datetime, timezone
from src.ai_lld_lab.booking.domain import Slot


def test_slot_book_and_release():
    slot = Slot(resource_id=uuid4(), start_time=datetime(2026,12,18,10,0,tzinfo=timezone.utc), end_time=datetime(2026,12,18,10,30,tzinfo=timezone.utc))
    assert slot.is_available
    slot.book()
    assert not slot.is_available
    slot.release()
    assert slot.is_available
