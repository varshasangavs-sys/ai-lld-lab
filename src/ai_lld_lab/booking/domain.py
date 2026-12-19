from datetime import datetime, timezone
from typing import Optional
from uuid import UUID, uuid4


class Customer:
    """Represents a customer in the booking system."""

    def __init__(
        self,
        name: str,
        email: str,
        phone: str,
        customer_id: Optional[UUID] = None,
        created_at: Optional[datetime] = None,
    ) -> None:
        if not name or not name.strip():
            raise ValueError("Customer name cannot be empty")
        if "@" not in email:
            raise ValueError("Invalid email address")
        if not phone or not phone.strip():
            raise ValueError("Customer phone cannot be empty")

        self.customer_id = customer_id or uuid4()
        self.name = name.strip()
        self.email = email.strip().lower()
        self.phone = phone.strip()
        self.created_at = created_at or datetime.now(timezone.utc)

    def __repr__(self) -> str:
        return (
            f"Customer(customer_id={self.customer_id}, name='{self.name}', "
            f"email='{self.email}', phone='{self.phone}', "
            f"created_at={self.created_at.isoformat()})"
        )


class Resource:
    """Represents a resource that can be booked (room, chair, staff member)."""

    def __init__(
        self,
        name: str,
        resource_type: str,
        resource_id: Optional[UUID] = None,
        location: Optional[str] = None,
        is_active: bool = True,
    ) -> None:
        if not name or not name.strip():
            raise ValueError("Resource name cannot be empty")
        if not resource_type or not resource_type.strip():
            raise ValueError("Resource type cannot be empty")

        self.resource_id = resource_id or uuid4()
        self.name = name.strip()
        self.resource_type = resource_type.strip()
        self.location = location.strip() if location else None
        self.is_active = is_active

    def __repr__(self) -> str:
        return (
            f"Resource(resource_id={self.resource_id}, name='{self.name}', "
            f"type={self.resource_type!r}, is_active={self.is_active})"
        )


class Slot:
    """Represents a specific time window for a resource."""

    def __init__(
        self,
        resource_id: UUID,
        start_time: datetime,
        end_time: datetime,
        slot_id: Optional[UUID] = None,
        is_available: bool = True,
        version: int = 1,
    ) -> None:
        if start_time >= end_time:
            raise ValueError("Start time must be before end time")
        if version < 1:
            raise ValueError("Version must be a positive integer")

        self.slot_id = slot_id or uuid4()
        self.resource_id = resource_id
        self.start_time = start_time
        self.end_time = end_time
        self.is_available = is_available
        self.version = version

    def book(self) -> None:
        if not self.is_available:
            raise ValueError("Slot is not available for booking")
        self.is_available = False
        self.version += 1

    def release(self) -> None:
        self.is_available = True
        self.version += 1

    def __repr__(self) -> str:
        return (
            f"Slot(slot_id={self.slot_id}, resource_id={self.resource_id}, "
            f"start={self.start_time.isoformat()}, end={self.end_time.isoformat()}, "
            f"available={self.is_available})"
        )


class Booking:
    """Represents a booking made by a customer."""

    VALID_STATUSES = {"pending", "confirmed", "cancelled", "completed", "expired"}

    def __init__(
        self,
        status: str,
        customer_id: UUID,
        slot_id: UUID,
        version: int = 1,
        booking_id: Optional[UUID] = None,
        created_at: Optional[datetime] = None,
        confirmed_at: Optional[datetime] = None,
        cancelled_at: Optional[datetime] = None,
    ) -> None:
        if status not in self.VALID_STATUSES:
            raise ValueError(f"Invalid booking status: {status}")
        if version < 1:
            raise ValueError("Version must be a positive integer")

        self.booking_id = booking_id or uuid4()
        self.customer_id = customer_id
        self.slot_id = slot_id
        self.status = status
        self.version = version
        self.created_at = created_at or datetime.now(timezone.utc)
        self.confirmed_at = confirmed_at
        self.cancelled_at = cancelled_at

    def confirm(self) -> None:
        """Transition booking to confirmed state."""
        if self.status != "pending":
            raise ValueError(f"Cannot confirm booking in status '{self.status}'")
        self.status = "confirmed"
        self.confirmed_at = datetime.now(timezone.utc)
        self.version += 1

    def cancel(self) -> None:
        """Transition booking to cancelled state."""
        if self.status == "cancelled":
            raise ValueError("Booking is already cancelled")
        if self.status == "completed":
            raise ValueError("Cannot cancel a completed booking")
        if self.status == "expired":
            raise ValueError("Cannot cancel an expired booking")
        self.status = "cancelled"
        self.cancelled_at = datetime.now(timezone.utc)
        self.version += 1

    def expire(self) -> None:
        """Transition booking to expired state (no-show or timeout)."""
        if self.status in {"cancelled", "completed", "expired"}:
            raise ValueError(f"Cannot expire booking in status '{self.status}'")
        self.status = "expired"
        self.version += 1

    def complete(self) -> None:
        """Transition booking to completed state."""
        if self.status != "confirmed":
            raise ValueError(f"Cannot complete booking in status '{self.status}'")
        self.status = "completed"
        self.version += 1

    def __repr__(self) -> str:
        return (
            f"Booking(booking_id={self.booking_id}, customer_id={self.customer_id}, "
            f"slot_id={self.slot_id}, status='{self.status}', version={self.version}, "
            f"created_at={self.created_at.isoformat()}, "
            f"confirmed_at={self.confirmed_at.isoformat() if self.confirmed_at else None}, "
            f"cancelled_at={self.cancelled_at.isoformat() if self.cancelled_at else None})"
        )
