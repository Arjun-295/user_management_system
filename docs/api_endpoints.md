# User Management System — Complete API Endpoint Reference

**Base URL:** `/api/v1`  
**Stack:** FastAPI · PostgreSQL · SQLAlchemy · JWT · RBAC  
**Database:** 6 core tables

---

## 1. Authentication APIs

**Base path:** `/api/v1/auth`

### Registration

`POST /auth/register` accepts:

```json
{
  "email": "user@example.com",
  "username": "new_user",
  "password": "a-password-with-at-least-8-characters",
  "full_name": "New User"
}
```

`full_name` is optional. A successful response should use the public user
schema and must not include the submitted password or its stored hash.

### Login

`POST /auth/login` uses the OAuth2 password form format
(`application/x-www-form-urlencoded`). Send the account email in the
`username` field:

```text
username=user@example.com&password=your-password
```

The response contains a Bearer access token. Send it on authenticated
requests as `Authorization: Bearer <access_token>`.

The access token includes the user ID, email, display name, and roles inside
its JSON-encoded `sub` claim, along with issuer, audience, issued-at, not-before,
expiry, token ID, and token type claims. The `roles` list is currently empty
because role assignments are not yet wired to the user model.

`POST /auth/logout` requires the current Bearer access token. It revokes that
token immediately; clients should also discard their local copy. Repeating the
logout request with the same unexpired token succeeds without creating
duplicate revocation records.

| Method | Endpoint | Access | Purpose |
|---|---|---|---|
| POST | `/auth/register` | Public | Register a new user |
| POST | `/auth/login` | Public | Authenticate user |
| POST | `/auth/refresh` | Refresh token | Refresh access token and rotate refresh token |
| POST | `/auth/logout` | Authenticated | Revoke current refresh-token session |
| POST | `/auth/logout-all` | Authenticated | Revoke all user sessions |
| POST | `/auth/change-password` | Authenticated | Change current user's password |

## 2. User Management APIs

**Base path:** `/api/v1/users`

| Method | Endpoint | Access | Purpose |
|---|---|---|---|
| GET | `/users` | Admin | List all users |
| POST | `/users` | Admin | Create user administratively |
| GET | `/users/{user_id}` | Admin | Retrieve user by ID |
| PATCH | `/users/{user_id}` | Admin | Update user details |
| DELETE | `/users/{user_id}` | Admin | Deactivate user |
| GET | `/users/profile` | Authenticated | Retrieve own profile |
| PATCH | `/users/profile` | Authenticated | Update own profile |
| PATCH | `/users/{user_id}/status` | Admin | Activate/deactivate account |

`GET /users/profile` reads the user's ID, email, and full name from the database.
The response includes the roles assigned to the user.

## 3. Role Management APIs

**Base path:** `/api/v1/roles`

| Method | Endpoint | Access | Purpose |
|---|---|---|---|
| POST | `/roles` | Admin | Create a role |
| GET | `/roles` | Admin | List all roles |
| GET | `/roles/{role_id}` | Admin | Retrieve role details |
| PATCH | `/roles/{role_id}` | Admin | Update role |
| DELETE | `/roles/{role_id}` | Admin | Delete role |
| GET | `/roles/{role_id}/users` | Admin | List users assigned to role |
| GET | `/roles/{role_id}/permissions` | Admin | List permissions assigned to role |

## 4. Permission Management APIs

**Base path:** `/api/v1/permissions`

| Method | Endpoint | Access | Purpose |
|---|---|---|---|
| POST | `/permissions` | Admin | Create permission |
| GET | `/permissions` | Admin | List permissions |
| GET | `/permissions/{permission_id}` | Admin | Retrieve permission |
| PATCH | `/permissions/{permission_id}` | Admin | Update permission |
| DELETE | `/permissions/{permission_id}` | Admin | Delete permission |

## 5. User-Role Assignment APIs

**Base path:** `/api/v1/users`

| Method | Endpoint | Access | Purpose |
|---|---|---|---|
| GET | `/users/{user_id}/roles` | Admin | Get user's assigned roles |
| POST | `/users/{user_id}/roles` | Admin | Assign role to user |
| DELETE | `/users/{user_id}/roles/{role_id}` | Admin | Remove role from user |

## 6. Role-Permission Assignment APIs

**Base path:** `/api/v1/roles`

| Method | Endpoint | Access | Purpose |
|---|---|---|---|
| POST | `/roles/{role_id}/permissions` | Admin | Assign permission to role |
| DELETE | `/roles/{role_id}/permissions/{permission_id}` | Admin | Remove permission from role |

## 7. Health and System APIs

**Base path:** `/api/v1`

| Method | Endpoint | Access | Purpose |
|---|---|---|---|
| GET | `/health` | Public | Check application health |
| GET | `/health/db` | Internal/Admin | Check database connectivity |

---

## API Summary

| API Category | Endpoint Count |
|---|---:|
| Authentication | 6 |
| User Management | 8 |
| Role Management | 7 |
| Permission Management | 5 |
| User-Role Assignment | 3 |
| Role-Permission Assignment | 2 |
| Health and System | 2 |
| **Total** | **33** |

## Implementation Order

1. User Registration
2. User CRUD
3. User Profile Management
4. Password Hashing and Login
5. JWT Authentication
6. Refresh Token Lifecycle
7. Role Management
8. Permission Management
9. User-Role Assignment
10. Role-Permission Assignment
11. RBAC Enforcement
12. Testing and Security Hardening

---

## Important Implementation Notes

- Never store plaintext passwords.
- Store hashed refresh tokens, not raw tokens.
- Never expose `hashed_password` in API responses.
- Use soft deletion for user deactivation.
- Enforce permissions at the backend.
- Use Pydantic request and response schemas.
- Keep business logic in services and database queries in repositories.
- Use Alembic for database migrations.
- Apply pagination to collection endpoints.
- Write integration tests for protected endpoints.

**Note:** `GET /auth/me` from the earlier proposal is consolidated into `GET /users/profile` to avoid duplicate functionality. The total of 33 reflects this consolidation.

**Future extensions:** Password recovery, email verification, and audit logging will require additional implementation and potentially additional database tables.
