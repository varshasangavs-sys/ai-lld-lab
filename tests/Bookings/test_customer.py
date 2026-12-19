from uuid import uuid4
from datetime import datetime, timezone
from ai_lld_lab.booking.domain import Customer

# Valid creation
c = Customer(name="Alice", email="Alice@Example.com", phone="+1234567890")
print(c)  # Should show auto-generated UUID, normalized email, UTC time
assert c.email == "alice@example.com"  # lowercased
assert c.created_at.tzinfo == timezone.utc

# Validation: empty name
try:
    Customer(name="", email="a@b.com", phone="123")
    print("FAIL: should have raised ValueError")
except ValueError as e:
    print("OK:", e)

# Validation: bad email
try:
    Customer(name="Bob", email="not-an-email", phone="123")
    print("FAIL: should have raised ValueError")
except ValueError as e:
    print("OK:", e)

# Validation: empty phone
try:
    Customer(name="Charlie", email="charlie@example.com", phone="")
    print("FAIL: should have raised ValueError")
except ValueError as e:
    print("OK:", e)