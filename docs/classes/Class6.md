-> Differnce blw entity and value object 
entity -> identy matters 
unique lifestyle
making each entity distinguishable , traceble 
Value Objects 
Value matters 
immutable 
equality by value 
->comparisons blw them 
example 
->>UML Diagram of class 
public vs private attributes and symbles 
association 
aggregation 
inheritance 
dependency
 all symbols and examples 
->Schema 
logical representation of database
 -> primary and forgen key
-> Edgecases handling and data base schema of the project 
-> Start domain.py that handles objects for each table requires 
explain all tables 



# Class 6 — Entity vs Value Object, UML, Schema & Edge Cases

> Day 6 of the AI-LLD-Lab roadmap: Domain model deep dive, UML notation, and database schema design.  
> This document captures everything learned today, references Class 5 concepts, and sets the foundation for the booking system's domain model.

---

## 1. Entity vs Value Object — The Fundamental Difference

| Aspect | **Entity** | **Value Object** |
|--------|----------|------------------|
| **Identity** | Has a unique identity that distinguishes it from other entities | **No identity** — defined only by its attributes |
| **Lifestyle** | Has a lifecycle: created, exists, changed, destroyed | **Immutable** — never changes after creation; any "modification" creates a new object |
| **Equality** | Equal if they have the **same identity** (same ID) | Equal if they have the **same value** (all attributes match) |
| **Example in Booking System** | `Customer` (has `customer_id`; two different customers with same name are different) | `Slot` (defined by `start_time + end_time + resource_id`; two slots with same times are equal) |

### Why This Matters for Your Booking System

- **`Customer` is an Entity**: `customer_id` matters. If Alice and Bob are two different customers, even if they have the same name, they are **different entities**. The system traces bookings by `customer_id`.

- **`Slot` is a Value Object**: A slot is **defined by its time window** (`start_time + end_time + resource_id`). If two slots have the same times on the same resource, they are **equal** — but in your system, each slot is a unique row in the database, so you treat them as entities with identity via `slot_id`.

- **Equality in Practice**:  
  ```python
  # Entity equality: same customer_id → same customer
  c1 = Customer(customer_id="c1", name="Alice", email="alice@b.com", phone="123")
  c2 = Customer(customer_id="c1", name="Alice", email="alice@b.com", phone="123")
  c1 == c2  # True (same identity)
  
  # Value object equality: same value → equal
  s1 = Slot(resource_id=r1, start=9, end=10)
  s2 = Slot(resource_id=r1, start=9, end=10)
  s1 == s2  # True (same value: same time window)
  ```

---

## 2. UML Class Diagram — Symbols & Notation

### 2.1 Basic Elements

| Symbol | Meaning | Example |
|--------|----------|---------|
| **Class name** | Centered in a rectangle | `class Customer` |
| **Attributes** | Listed below name, underlined if `<<entity>>` | `+customer_id: UUID` |
| **Operations/Methods** | Listed below attributes, prefixed with symbols | `+confirm(): void` |
| **Visibility** | Symbols control access | |
| `+` | **Public** — accessible from anywhere | `+confirm()` |
| `-` | **Private** — only inside the class | `-_version: int` |
| `#` | **Protected** — class and subclasses | `#_name: str` |
| `~` | **Package/public to package** | `~_internal: str` |

### 2.2 Relationship Symbols

| Symbol | Relationship | Example |
|--------|--------------|---------|
| **1 → 1** | One-to-one | `Customer` → `profile: Profile` |
| **1 → * / 0..*** | One-to-many (optional) | `Customer` → `*Booking` |
| **1 → 1..1** | One-to-one (mandatory) | `Customer` → `1profile: Profile` |
| **∎** | Aggregation (whole/part, whole can exist without part) | `Order` ∎ `LineItem` |
| **◻** | Composition (whole/part, whole cannot exist without part) | `Order` ◻ `Payment` |
| **→** | Association / dependency | `Customer` → `uses` `PaymentService` |
| **↦** | Dependency / realization | `Booking` → implements `BookingState` |

### 2. Example UML Diagram for Your Booking System

```
┌─────────────┐          ┌─────────────┐
│   Customer  │          │   Resource  │
│-------------│          │-------------│
│ +customer_id: UUID PK ││ +resource_id: UUID PK │
│ +name: str │          │ +name: str │
│ +email: str │          │ +resource_type: str │
│ +phone: str │          │ +location: str │
│ +bookings(): Booking* ││ +is_active: bool │
│ └───────────┘          │ └─────────────┘
│                        │
│                        │ 1..* (aggregation)
│                        ▼
┌─────────────┐          ┌─────────────┐
│    Slot     │          │   Booking   │
│-------------│          │-------------│
│ +slot_id: UUID PK ││ +booking_id: UUID PK │
│ +start_time: datetime ││ +customer_id: UUID │
│ +end_time: datetime ││ +slot_id: UUID │
│ +is_available: bool ││ +status: str │
│ +version: int │          │ +status: str │
│ +book(): void │          │ +confirm(): void │
│ +release(): void │          │ +cancel(): void │
│ └─────────────┘          │ +expire(): void │
│                        │ +complete(): void │
└─────────────┘          └─────────────┘
```

**Key Relationships:**
- `Customer` 1 → * `Booking` (one customer has many bookings)
- `Resource` 1 → * `Slot` (one resource has many time slots)
- `Slot` 1 → 0..1 `Booking` (a slot can have at most one booking — prevents double-booking)

---

## 3. Database Schema — Primary & Foreign Keys

### 3.1 Your Normalized Schema (from `schema.sql`)

| Table | Primary Key | Foreign Keys | Indexes / Constraints |
|-------|-------------|--------------|----------------------|
| `customers` | `customer_id` (UUID PK) | — | — |
| `resources` | `resource_id` (UUID PK) | — | — |
| `slots` | `slot_id` (UUID PK) | `resource_id → resources` | `(start_time, is_available)`, `(resource_id, start_time)` |
| `bookings` | `booking_id` (UUID PK) | `customer_id → customers`, `slot_id → slots` | `(customer_id)`, `(slot_id)`, **unique partial index** on `(slot_id)` where `status = 'confirmed'` |
| `idempotency_keys` | `key` (UUID PK) | `booking_id → bookings` | — |

### 3.2 Key Concepts

| Concept | Meaning |
|---------|---------|
| **Primary Key (PK)** | Uniquely identifies each row in a table. In your schema, `customer_id`, `resource_id`, `slot_id`, `booking_id` are UUIDs. |
| **Foreign Key (FK)** | Ensures referential integrity — e.g., `bookings.customer_id → customers(customer_id)` means every booking must reference a valid customer. |
| **Partial Unique Index** | `UNIQUE (slot_id) WHERE status = 'confirmed'` — prevents **double-booking**: only one `confirmed` booking per slot is allowed. |
| **Version Column** | `slots.version` and `bookings.version` — used for **optimistic concurrency control**. When updating, you check the version matches before writing. |

### 3.3 Edge Cases Handled by Schema

| Edge Case | Schema Solution |
|-----------|-----------------|
| **Double booking** | Partial unique index on `bookings(slot_id)` where `status = 'confirmed'` |
| **Orphaned bookings** | `ON DELETE RESTRICT` or `ON DELETE CASCADE` on foreign keys |
| **Concurrency conflicts** | `version` column + optimistic locking in domain code |
| **Idempotent retries** | `idempotency_keys` table — stores `key → booking_id` mapping |
| **Soft deletes** | `is_active` flag on `resources`; `status` column on `bookings` instead of physical deletion |

---

## 4. Edge Cases & Database Schema for Your Project

### 5.1 Booking State Transitions (Schema + Code)

Your `Booking` class enforces these transitions (from `Class5.md` Section 5):

| From → To | Allowed? | Condition |
|-----------|----------|-----------|
| `pending` → `confirmed` | ✅ | Within confirmation timeout |
| `pending` → `cancelled` | ✅ | Before confirmation |
| `pending` → `expired` | ✅ | Confirmation deadline passes |
| `confirmed` → `cancelled` | ✅ | Within 24h of appointment |
| `confirmed` → `completed` | ✅ | Appointment time passed + service delivered |
| `confirmed` → `expired` | ✅ | No-show (appointment time passed) |
| `cancelled` → `confirmed` | ❌ | Never allowed |
| `completed` → `cancelled` | ❌ | Never allowed |
| `expired` → `confirmed` | ❌ | Never allowed |

### 5.2 Concurrency & Versioning

Your domain uses **optimistic locking** via a `version` column:

1. **Read**: Customer reads slot → `version = 5`
2. **Write**: App attempts `UPDATE slots SET is_available = false, version = version + 1 WHERE slot_id = X AND version = 5`
3. **Result**: 
   - `1 row updated` → Success (no concurrent modification)
   - `0 rows updated` → Someone else modified it first; retry or show "slot just taken"

### 5.3 Idempotency — Preventing Duplicate Bookings

| Scenario | Handling |
|----------|----------|
| Customer clicks "Book" → network drops → clicks again | `idempotency_keys` table stores `key → booking_id` mapping. On retry, server returns original booking. |
| Two different customers try to book the same slot concurrently | Optimistic locking + unique DB index prevents double-booking. |

---

## 6. Summary — What I  Learned Today

| Concept | Key Takeaway |
|---------|--------------|
| **Entity vs Value Object** | Entities have identity (`customer_id`); value objects are defined by value (`slot` by time window). |
| **UML Diagram** | Symbols: `+` (public), `-` (private), `#` (protected), `1→*`, `◻` (composition), `∎` (aggregation). |
| **Schema Design** | PKs, FKs, partial unique indexes, version columns for concurrency, idempotency keys. |
| **Edge Cases** | Double booking (unique index), idempotent retries (idempotency key), state machine transitions, concurrency (version column). |
| **Your Domain Model** | `Customer` (entity), `Resource` (entity), `Slot` (value object with identity), `Booking` (entity with state machine). |

---

## 7. Files Written Today

| File | Purpose |
|------|---------|
| `src/ai_lld_lab/booking/domain.py` | `Customer`, `Resource`, `Slot`, `Booking` classes with validation, state machine, version fields |
| `src/ai_lld_lab/booking/__init__.py` | Exports all 4 classes |
| `src/ai_lld_lab/booking/schema.sql` | Normalized SQL schema with PKs, FKs, indexes, unique constraints |
| `tests/Bookings/test_customer.py` | 8 test cases for Customer |
| `tests/Bookings/test_resource.py` | 4 test cases for Resource |
| `tests/Bookings/test_slots.py` | 6 test cases for Slot |
| `tests/Bookings/test_bookings.py` | 11 test cases for Booking state machine |

---

## 8. Next Steps (Day 7)

- Implement **FastAPI routes** that delegate to domain classes
- Add **database adapters** (SQLAlchemy or raw SQL) for persistence
- Implement **idempotency key** handling in the API layer
- Mark **Day 6 complete** on your roadmap HTML

---

**Your Day 6 is complete** — you now have a solid foundation in entity vs value object theory, UML notation, database schema design with edge cases, and a working domain model for your booking system.