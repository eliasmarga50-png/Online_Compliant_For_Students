# Database Migration & MongoDB Integration Plan

## 1. Django + MongoDB Compatibility Investigation

Django's built-in ORM (`django.db.models`) and `makemigrations`/`migrate` framework are tightly coupled to relational SQL databases. Using `djongo` is unmaintained and incompatible with Django 6.x / Python 3.13, and `mongoengine` has fragile compatibility with `pymongo >= 4.9` and Python 3.13.

### Selected Approach: **PyMongo + Pydantic v2 + Repository/Service Layer**
- **Driver**: Official `pymongo` (`4.20.3` installed) for direct, high-performance MongoDB access, aggregation pipelines, and index management.
- **Schema & Validation**: `pydantic` v2 (`2.14.4` installed) models for strict document validation, serialization, and type-safe defaults before persistence, paired with DRF serializers for HTTP request/response validation.
- **Testing**: `mongomock` (`4.3.0` installed) or an isolated test MongoDB database for fast, deterministic unit and integration tests.

### Why This Approach Is Appropriate
1. **Full Python 3.13 & Django 6.1 Compatibility**: Zero ORM monkey-patching or broken third-party Django-SQL shims.
2. **Explicit Document Modeling**: Models embrace MongoDB idioms (embedded subdocuments where appropriate, `ObjectId` references where collections scale independently, and aggregation pipelines for analytics).
3. **Clean Separation of Concerns**: Views -> DRF Serializers -> Services -> Repositories -> PyMongo Collections.

---

## 2. Core MongoDB Collections & Relationships

| Collection | Purpose | Key References |
| --- | --- | --- |
| `users` | Students, Department Admins, Superadmins | `department_id` -> `departments._id` |
| `departments` | University departments & routing rules | `head_admin_id` -> `users._id` |
| `complaint_categories` | Configurable categories & default department | `default_department_id` -> `departments._id` |
| `complaints` | Core complaint records & SLA deadlines | `student_id`, `department_id`, `category_id`, `assigned_to` |
| `complaint_messages` | Public conversation & internal admin notes | `complaint_id`, `sender_id` |
| `complaint_status_history` | Immutable audit trail of status transitions | `complaint_id`, `changed_by` |
| `complaint_assignments` | Staff assignment history | `complaint_id`, `assigned_to`, `assigned_by` |
| `complaint_attachments` | File metadata, MIME, size, checksum, storage path | `complaint_id`, `uploaded_by` |
| `notifications` | In-app notifications & read state | `user_id`, `complaint_id` |
| `feedback_ratings` | Student satisfaction ratings & comments | `complaint_id`, `student_id` |
| `audit_logs` | Security & administrative action logs | `actor_id`, `target_id` |
| `system_settings` | Institutional SLA & configuration settings | Singleton/keyed config |
| `token_blacklist` | Revoked/rotated JWT refresh tokens (TTL indexed) | `user_id`, `jti` |

---

## 3. Authentication, Validation, Indexing & Limitations

- **Authentication**: Custom DRF `BaseAuthentication` backend validating `PyJWT` / `SimpleJWT` tokens against the `users` collection (`ObjectId` subject), with `pbkdf2_sha256` / Django password hashers (`django.contrib.auth.hashers`) for password hashing.
- **Database Validation**: Dual-layer validation: Pydantic schemas in Python + MongoDB `$jsonSchema` validators where supported.
- **Index Management**: Idempotent `ensure_indexes()` bootstrapper run at app startup / management command creating unique indexes (`users.email`, `users.student_id`, `complaints.tracking_number`), compound query indexes (`complaints.(department_id, status, created_at)`, `notifications.(user_id, is_read, created_at)`), and TTL index on `token_blacklist.expires_at`.
- **Known Limitations**:
  - Django's built-in `/admin/` site and `django.contrib.auth` ORM commands (`createsuperuser`, `migrate`) do not operate on MongoDB collections; management commands (`create_superadmin`, `seed_data`, `ensure_indexes`) will replace them.
  - Multi-document ACID transactions require a MongoDB replica set; single-document atomic updates and compensating logic will be used for standalone deployments.
