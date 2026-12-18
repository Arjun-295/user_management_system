# API Logging

## Log files and configuration

The logging configuration in [app/core/logging.py](../app/core/logging.py)
creates the root-level `logs/` directory and configures two rotating files:

- `logs/app.log` receives INFO and higher.
- `logs/error.log` receives ERROR and CRITICAL.

Each file is limited to 5 MB and retains up to five backups. The formatter
includes the timestamp, severity, logger name, and message. `get_logger(name)`
provides named loggers for application modules.

The `LOG_LEVEL` setting in [app/core/config.py](../app/core/config.py) is read
from the existing `.env` settings source. Set, for example, `LOG_LEVEL=INFO` in
`.env`; the default is INFO.

## Where application log entries originate

- [app/main.py](../app/main.py) configures logging at startup and logs each HTTP
  request's method, path, status, and duration. Unhandled request exceptions
  are logged with their exception type. Query strings are excluded.
- [app/services/auth_services.py](../app/services/auth_services.py) logs
  registration and authentication outcomes, including rejected attempts and
  transaction failures.
- [app/repositories/user_repository.py](../app/repositories/user_repository.py)
  logs user-list query counts and user-record creation within the current
  transaction.
- [app/repositories/token_repository.py](../app/repositories/token_repository.py)
  logs access-token revocation outcomes without including token identifiers.
- [app/db/session.py](../app/db/session.py) emits DEBUG events when database
  sessions open and close. The file handlers only retain INFO and higher.

Log messages intentionally omit passwords, JWTs, refresh tokens, API keys,
request bodies, and other credential values.

## Execution summary

Logging was added without changing API business logic. The test suite completed
successfully: 13 tests passed, including checks for level filtering, file
creation, error separation, rotation, and environment configuration. A direct
middleware smoke check confirmed that request status and duration are logged
without query parameters. The optional Starlette `TestClient` integration check
could not run because `httpx2` is not installed.
