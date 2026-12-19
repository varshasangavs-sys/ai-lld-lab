import pytest
from datetime import datetime, timezone
from uuid import uuid4
from ai_lld_lab.booking.domain import Booking


def test_booking_creation():
    b = Booking(status="pending", customer_id=uuid4(), slot_id=uuid4())
    assert b.status == "pending"
    assert b.version == 1
    assert b.booking_id is not None
    assert b.confirmed_at is None
    assert b.cancelled_at is None


def test_booking_confirm_transitions_to_confirmed():
    b = Booking(status="pending", customer_id=uuid4(), slot_id=uuid4())
    b.confirm()
    assert b.status == "confirmed"
    assert b.confirmed_at is not None
    assert b.version == 2


def test_booking_cancel_transitions_to_cancelled():
    b = Booking(status="pending", customer_id=uuid4(), slot_id=uuid4())
    b.cancel()
    assert b.status == "cancelled"
    assert b.cancelled_at is not None
    assert b.version == 2


def test_booking_expire_transitions_to_expired():
    b = Booking(status="pending", customer_id=uuid4(), slot_id=uuid4())
    b.expire()
    assert b.status == "expired"
    assert b.version == 2


def test_booking_complete_transitions_to_completed():
    b = Booking(status="confirmed", customer_id=uuid4(), slot_id=uuid4())
    b.complete()
    assert b.status == "completed"
    assert b.version == 2


def test_cannot_confirm_non_pending():
    b = Booking(status="cancelled", customer_id=uuid4(), slot_id=uuid4())
    with pytest.raises(ValueError, match="Cannot confirm booking in status"):
        b.confirm()


def test_cannot_cancel_completed():
    b = Booking(status="completed", customer_id=uuid4(), slot_id=uuid4())
    with pytest.raises(ValueError, match="Cannot cancel a completed booking"):
        b.cancel()


def test_cannot_cancel_already_cancelled():
    b = Booking(status="cancelled", customer_id=uuid4(), slot_id=uuid4())
    with pytest.raises(ValueError, match="Booking is already cancelled"):
        b.cancel()


def test_cannot_complete_non_confirmed():
    b = Booking(status="pending", customer_id=uuid4(), slot_id=uuid4())
    with pytest.raises(ValueError, match="Cannot complete booking in status"):
        b.complete()


def test_invalid_status_rejected():
    with pytest.raises(ValueError, match="Invalid booking status"):
        Booking(status="unknown", customer_id=uuid4(), slot_id=uuid4())
import pytest
from datetime import datetime, timezone
from uuid import uuid4
from src.ai_lld_lab.booking.domain import Booking

def test_booking_state_machine():
    b = Booking(status="pending", customer_id=uuid4(), slot_id=uuid4())
    assert b.status == "pending"
    b.confirm()
    assert b.status == "confirmed"
    b.cancel()
    assert b.status == "cancelled"

def test_cannot_cancel_completed():
    b = Booking(status="completed", customer_id=uuid4(), slot_id=uuid4())
    with pytest.raises(ValueError):
        b.cancel()
