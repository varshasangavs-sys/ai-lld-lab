# Booking System — Feature Requirements

> **Stage:** Day 6 — Initial requirements finalization.  
> **Scope:** Complete booking feature specification. Implementation will be split across subsequent days.

---

## 1. Problem Statement

Small service businesses (clinics, salons, coaching centres) lose hours daily to repetitive booking tasks:

- Phone calls and messages asking "When are you open?"
- Manual appointment rescheduling
- Double-booking the same slot
- No-shows with no cancellation policy enforcement
- Booking logic tangled inside route handlers, so one rule change touches 10+ files

**Goal:** A seamless, reliable booking backend where customers can view availability, book, cancel, and reschedule with confidence, while all business rules live in a single, testable domain layer.

---

## 2. Goals & Success Criteria

| Goal | Success Metric |
|------|----------------|
| Single source of truth | All booking rules enforced inside domain classes (`Booking`, `Slot`), not route handlers |
| No double booking | Database-level guarantee: at most one `confirmed` booking per slot |
| Idempotent bookings | Retrying a booking request with the same key returns the original booking |
| Transparent cancellation | Customers can cancel within a configurable window; slot is released immediately |
| Audit trail | Every booking state change is traceable (created, confirmed, cancelled, expired, completed) |


## 3. Actors

| Actor | Role |
|-------|------|
| **Customer** | Views availability, books, cancels, reschedules appointments |
| **Business Staff** | Manages resources, operating hours, services, views bookings |
| **System** | Enforces rules, emits traces, handles retries and idempotency |


## 4. Functional Requirements

### FR-1: View Availability
- Customer can query available slots for a resource within a date range.
- Results reflect real-time availability (booked slots excluded).
- Times are displayed in the customer's local time zone; stored in UTC.

### FR-2: Book a Slot
- Customer selects an available slot and provides customer details.
- System creates a booking in `pending` state.
- System reserves the slot temporarily using concurrency control.
- If the slot is taken by another concurrent request, the customer receives: *"This slot was just booked. Please choose another."*

### FR-3: Confirm a Booking
- A `pending` booking transitions to `confirmed` after payment or explicit confirmation.
- Confirmation must occur within a configurable timeout (e.g., 15 minutes), otherwise the booking auto-expires.

### FR-4: Cancel a Booking
- Customer can cancel a `pending` or `confirmed` booking.
- If `confirmed`, cancellation is allowed only within the business-defined window (e.g., 24 hours before appointment).
- On successful cancellation, the slot is released and becomes available for others.

### FR-5: Reschedule a Booking
- Treated as cancel + book. The original slot is released; the new slot is subject to availability and concurrency checks.

### FR-6: Idempotent Booking Requests
- Client sends an `idempotency_key` with each booking request.
- If the same key is reused (network retry), the server returns the existing booking without creating a duplicate.

### FR-7: Booking State Machine
- Valid states: `pending`, `confirmed`, `cancelled`, `expired`, `completed`.
- Only valid transitions are permitted (see Section 5).

### FR-8: Resource & Slot Management (Staff)
- Staff can define resources (rooms, chairs, providers) and their operating hours.
- System generates slots based on service duration and resource availability.

### FR-9: Traces & Observability
- Every booking state change emits an event with request ID for tracing failed or suspicious transitions.


## 5. Booking State Machine

```
                    ┌─────────────┐
                    │  pending    │
                    └──────┬──────┘
        confirm           │ expire (timeout)
        (payment/explicit) │
                    ┌──────▼──────┐         ┌─────────────┐
                    │ confirmed   │────────▶│  completed  │
                    └──────┬──────┘  service │ (done)      │
        cancel (≤24h)      │ no-show         └─────────────┘
                    ┌──────▼──────┘
                    │ cancelled │
                    └───────────┘
```

| Transition | Condition | Triggered By |
|------------|-----------|--------------|
| `pending` → `confirmed` | Within confirmation timeout; slot still available | Customer / System |
| `pending` → `cancelled` | Before confirmation | Customer |
| `pending` → `expired` | Confirmation deadline passes | System (scheduler) |
| `confirmed` → `cancelled` | Within cancellation window (e.g., 24h before) | Customer |
| `confirmed` → `completed` | Appointment time passed + service delivered | System / Staff |
| `confirmed` → `expired` | Appointment time passed, no-show | System |

### Invalid Transitions (Rejected by Domain Class)
- `cancelled` → `confirmed`
- `completed` → `cancelled`
- `expired` → `confirmed`
- `cancelled` → `completed`


## 6. Concurrency & Race Condition Handling

### Problem
Two customers request the same slot at the same millisecond.

### Solution: Optimistic Locking + Database Guardrail

1. **Version Column:** Every `Slot` and `Booking` row has a `version` integer.
2. **Read:** Customer reads slot → `version = 5, available = true`.
3. **Write Attempt:** `UPDATE slots SET available = false, version = version + 1 WHERE slot_id = X AND version = 5`.
4. **Result:**
   - `1 row updated` → First customer wins. Proceed to create booking.
   - `0 rows updated` → Second customer loses. Slot version changed. Return: *"Slot just taken."*

### Database-Level Safety Net
Unique partial index:
- Only one `confirmed` booking allowed per `slot_id`.
- Even if application logic fails, the database physically rejects a second confirmed booking for the same slot.


## 7. Idempotency (Network Hiccup Protection)

### Problem
Customer clicks "Book." Server creates booking but response is lost. Customer clicks again → duplicate booking.

### Solution
- Client generates a UUID `idempotency_key` before every mutating request (book, cancel, reschedule).
- Server stores key → booking_id mapping.
- On retry with same key, server returns the original result without executing logic again.

### Table: `idempotency_keys`
| Column | Type |
|--------|------|
| `key` | UUID (PK) |
| `booking_id` | FK → bookings |
| `created_at` | Timestamp |


## 8. Domain Model (Logical Structure)

### 8.1 Entities (have identity, lifecycle)

| Entity | Key Attributes | Responsibility |
|--------|----------------|----------------|
| `Customer` | `customer_id`, `name`, `email`, `phone`, `created_at` | Holds customer identity; linked to many bookings |
| `Resource` | `resource_id`, `name`, `type`, `location`, `is_active` | Represents a bookable asset (room, chair, staff member) |
| `Booking` | `booking_id`, `customer_id`, `slot_id`, `status`, `version`, `created_at`, `confirmed_at`, `cancelled_at` | The reservation; enforces state transitions and cancellation policy |

### 8.2 Value Objects (defined by attributes, no identity)

| Value Object | Key Attributes | Responsibility |
|--------------|----------------|----------------|
| `Slot` | `slot_id`, `resource_id`, `start_time` (UTC), `end_time` (UTC), `is_available`, `version` | A specific time window; knows if it can be booked |
| `Money` | `amount`, `currency` | Service price (if payment is introduced later) |
| `TimeWindow` | `start`, `end` | Represents operating hours or appointment window |

### 8.3 Domain Services (logic spanning multiple entities)

| Service | Responsibility |
|---------|----------------|
| `BookingService` | Orchestrates `Slot.book()` + `Booking.create()` + idempotency check |
| `AvailabilityService` | Queries slots filtered by resource, date range, and availability |
| `CancellationService` | Validates cancellation window, releases slot, updates booking state |


## 9. Database Schema (Normalized)

| Table | PK | FKs | Indexes |
|-------|----|-----|---------|
| `customers` | `customer_id` | — | — |
| `resources` | `resource_id` | — | — |
| `slots` | `slot_id` | `resource_id` → `resources` | `(start_time, is_available)`, `(resource_id, start_time)` |
| `bookings` | `booking_id` | `customer_id` → `customers`, `slot_id` → `slots` | `(customer_id)`, `(slot_id)` |
| `idempotency_keys` | `key` | `booking_id` → `bookings` | — |

### Constraints
- `slots.version` — integer, default 1, incremented on availability change.
- `bookings.version` — integer, default 1, incremented on status change.
- `bookings.status` — check constraint: `IN ('pending','confirmed','cancelled','expired','completed')`.
- Partial unique index on `bookings(slot_id)` where `status = 'confirmed'`.


## 10. API Contract (Thin Layer)

The API layer delegates entirely to domain classes. Example endpoints:

| Endpoint | Method | Domain Action |
|----------|--------|---------------|
| `/resources` | GET | List active resources |
| `/resources/{id}/slots` | GET | Query available slots (date range) |
| `/bookings` | POST | `BookingService.book(customer_id, slot_id, idempotency_key)` |
| `/bookings/{id}/confirm` | POST | `Booking.confirm()` |
| `/bookings/{id}/cancel` | POST | `Booking.cancel()` (validates cancellation window) |
| `/bookings/{id}` | GET | Return booking state + trace |


## 11. Non-Functional Requirements

| Requirement | Detail |
|-------------|--------|
| **Consistency** | Strong consistency for booking creation (read-your-writes) |
| **Availability** | Read availability can be eventually consistent; writes must be consistent |
| **Auditability** | Every state change logged with request ID, timestamp, old/new status |
| **Testability** | Domain classes are pure Python — unit testable without database or FastAPI |


## 12. Edge Cases Covered

| Edge Case | Handling |
|-----------|----------|
| Double booking under concurrent requests | Optimistic locking + unique DB index |
| Network retry after booking created | Idempotency key returns original booking |
| Cancellation after deadline | `Booking.cancel()` raises error; slot not released |
| Booking a past slot | Rejected by domain logic (`start_time < now`) |
| Slot release after cancellation | `Slot.release()` sets `is_available = true` |
| No-show | Auto-transition `confirmed` → `expired` after appointment time |
| Time zone confusion | Store UTC; convert to local only at API/UI boundary |
| Orphaned bookings if customer deleted | Foreign key `ON DELETE RESTRICT` |


## 13. Definition of Done (Feature Complete)

- [ ] Domain classes enforce all booking rules (no logic in route handlers)
- [ ] Schema supports concurrency (version columns, unique indexes)
- [ ] Idempotency keys prevent duplicate bookings on retry
- [ ] State machine rejects invalid transitions
- [ ] Cancellation within window releases the slot
- [ ] All edge cases handled and tested
- [ ] API is a thin layer over domain services

