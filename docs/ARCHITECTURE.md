# Dormie architecture design

Dormie is a local-first web application for one shared dormitory. React renders the responsive UI, FastAPI provides the API and business logic, and MySQL handles persistence. SQLite supports local demos and isolated tests. phpMyAdmin connects to the same MySQL server for database administration.

## System structure

```mermaid
flowchart LR
    R["Resident"]
    UI["Responsive React UI<br/>Vite build, existing CSS and artwork"]
    WEB["FastAPI / Uvicorn<br/>Built frontend, API, session middleware"]
    API["JSON API<br/>Validation, authorization, transactions"]
    SVC["Domain services<br/>Authentication, allocation, delegation, reporting"]
    ORM["SQLAlchemy session and models"]
    DB[("MySQL")]
    MIG["Alembic migrations"]
    ADMIN["phpMyAdmin"]
    OP["Database operator"]

    R --> UI
    UI -->|"GET / and static assets"| WEB
    UI -->|"Same-origin /api requests"| WEB
    WEB --> API
    API --> SVC
    API --> ORM
    SVC --> ORM
    ORM --> DB
    MIG -->|"Schema and constraints"| DB
    OP --> ADMIN
    ADMIN -->|"MySQL connection"| DB
```

| Component | Responsibility | Implementation |
| --- | --- | --- |
| Browser | React components render workflows and manage the selected resident, selected week, and detail panel state. The authenticated account is independent of the resident carousel. | [React application](../frontend/src/main.jsx) and [shared CSS](../app/static/style.css). |
| Web entry point | Serves the page and assets, configures signed session cookies, and applies request and response security rules. | [Application](../app/main.py) |
| API | Validates payloads with Pydantic, resolves the acting resident, verifies CSRF for authenticated writes, and commits changes. Some straightforward writes, including rating and availability updates, live here. | [Routes](../app/api/routes.py) |
| Services | Verify credentials, allocate chores, resolve responsibility, enforce delegation and completion rules, and compute workload totals. | [Authentication](../app/services/auth.py), [Domain logic](../app/services/core.py) |
| Persistence | Provides a request-scoped SQLAlchemy session and enforces relational integrity with constraints and dialect-specific migration guards. | [Database setup](../app/db.py), [Models](../app/models/__init__.py), [Migrations](../alembic/versions/) |
| Database administration | Opens a separate MySQL connection under the operator's MySQL account to inspect the schema and data. | [phpMyAdmin configuration](https://docs.phpmyadmin.net/en/latest/config.html) |

## React frontend

- Vite builds `frontend/` into `frontend/dist/`. FastAPI serves the compiled entry at `/` and generated files under `/react-assets`. If the build is absent, the root endpoint returns build instructions. The API remains available for Vite development.
- The shared API client uses relative `/api` requests. The browser reads its signed-in resident and CSRF token from `/api/me`. Authenticated writes send `X-CSRF-Token`, and FastAPI handles workload calculations and authorization.
- Hash navigation preserves existing page links. The dashboard tracks the viewed resident separately from the signed-in account. A new account moves through availability and ratings before entering the dashboard. The setup step survives refreshes in the same tab.
- The [Vite development configuration](../frontend/vite.config.js) proxies `/api` and `/static` to FastAPI without changing the browser-facing Host header. [Vite proxy options](https://vite.dev/config/server-options.html#server-proxy), [Vite production build guide](https://vite.dev/guide/build.html).
- Run `npm --prefix frontend run build` and `python scripts/browser_check.py` to exercise the built frontend against a temporary seeded database.

## Data model

```mermaid
erDiagram
    RESIDENT ||--o{ AVAILABILITY : sets
    RESIDENT ||--o{ CHORE_RATING : submits
    CHORE ||--o{ CHORE_RATING : receives
    RESIDENT ||--o{ ASSIGNMENT : originally_receives
    CHORE ||--o{ ASSIGNMENT : scheduled_as
    WEEK ||--o{ ASSIGNMENT : contains
    ASSIGNMENT ||--o{ DELEGATION : has_request_history
    RESIDENT ||--o{ DELEGATION : named_as_substitute
```

- **Ratings and availability.** One integer rating from 1 to 5 per resident and chore. One recurring availability record per resident and weekday. Missing availability makes a resident ineligible for generation on that weekday.
- **Assignments.** One assignment per chore and week. Each stores the original assignee, due date, workload points, generation rationale, and completion state. Points and rationale capture the inputs at generation time so later edits to ratings or availability preserve the historical explanation.
- **Delegations.** An assignment can accumulate request history and can have at most one pending or accepted request at a time. An accepted request identifies the current responsible resident. The original assignee stays recorded on the assignment.
- **Workload.** Reports derive original, actual, and completed points from assignments and accepted delegations. Original points follow the original assignee, actual points follow current responsibility, and completed points count completed assignments for the responsible resident. The service returns weekly, four-week, cumulative, and average views.

## Weekly allocation

1. A resident sends `POST /api/weeks/generate` for the current or an upcoming Monday. Scheduling follows the Asia/Manila calendar and weeks run through Sunday.
2. The service averages each active chore's ratings from active residents. An unrated active chore blocks generation before the week or assignments are created.
3. The service processes missing chores in descending score order, using chore ID to break ties. An eligible resident must be active, explicitly available on the due weekday, and have joined by the due date.
4. The service selects the resident with the lowest sum of historical average actual points and points already assigned to their current responsibility that week. Ties go to the resident with fewer current-week chores, then the lowest resident ID. The historical window uses up to four ended calendar weeks, with weeks wholly before the resident joined excluded from their average.
5. The service stores the points and rationale, including eligible candidates and their burdens at the time of selection. Chores with no eligible resident are returned as warnings. A repeat request fills missing chores and preserves existing assignments.

## Delegation and completion

The original assignee requests a substitute. The named substitute can accept or reject, and the original assignee can cancel while the request is pending. Acceptance rechecks eligibility and transfers responsibility. Only the currently responsible resident can mark the chore complete. Completing a chore while a request is pending cancels the request in the same transaction. Completion timestamps are stored in UTC and displayed in Asia/Manila.

SQLite uses `BEGIN IMMEDIATE` and a partial unique index for live delegations. MySQL uses an InnoDB transaction with a lock on the singleton `app_write_lock` row and a generated-column unique index for live delegations. These guards serialize competing application writes and enforce uniqueness at the database layer. For example, if completion wins a race with acceptance, the late acceptance sees a request that is already cancelled.

## MySQL and phpMyAdmin setup

For native local installs on the same machine, use `127.0.0.1` and the MySQL port (commonly `3306`) in both Dormie's `DATABASE_URL` and phpMyAdmin's server configuration. Use the actual database name if it differs from `dormie`.

1. Start MySQL and point FastAPI at it from PowerShell. Use the password for the Dormie MySQL account and URL-encode reserved characters in the password.

   ```powershell
   $env:DATABASE_URL = 'mysql+pymysql://dormie:replace-me@127.0.0.1:3306/dormie?charset=utf8mb4'
   python -m alembic upgrade head
   ```

2. In a local phpMyAdmin installation, set the host, port, and login mode on the existing server entry in `config.inc.php`.

   ```php
   $cfg['Servers'][$i]['host'] = '127.0.0.1';
   $cfg['Servers'][$i]['port'] = '3306';
   $cfg['Servers'][$i]['auth_type'] = 'cookie';
   ```

3. Open phpMyAdmin at the URL configured by its web server, commonly `http://localhost/phpmyadmin/` for a local Apache install. Sign in with a MySQL account that has access to `dormie`, select the schema, and verify in the SQL tab with `SELECT DATABASE(), VERSION();` and `SHOW TABLES;`. The schema should contain the seven domain tables plus `alembic_version` and `app_write_lock`. Use Alembic for schema changes so migrations also install the required MySQL triggers and indexes.

If phpMyAdmin runs in a container, set its database host from the container's point of view. For example, use the MySQL service name if both run on the same Compose network. If phpMyAdmin comes with XAMPP and you already have MySQL, point phpMyAdmin at your existing MySQL host and port. You can use XAMPP's Apache to serve phpMyAdmin while your existing MySQL service handles the database.

## Deployment and boundaries

- The target setup uses MySQL 8.0.16+ through `DATABASE_URL`. The existing backend also supports SQLite for isolated tests and demos, including when `DATABASE_URL` is unset. Demo data is loaded separately with `python -m app.seed`. See [backend setup instructions](../README.md).
- The documented server binds to loopback. Passwords are hashed with Argon2id. Signed session cookies are HttpOnly and SameSite=Strict, use a one-day lifetime, and support the Secure flag when serving HTTPS. Configure `SECRET_KEY` for sessions to survive restarts. Delegation reasons are scoped to participants. See [security and deployment decisions](../DECISIONS.md).
- The single database and serialized write path fit the single-dorm scope. Reporting currently loads assignment rows and aggregates in Python, which makes assignment history size and resident count the main drivers of reporting work. The deployment scope is a local classroom application.
- The repository includes API, domain, migration, concurrency, MySQL schema, and browser workflow checks. See [recorded verification](../TEST_RESULTS.md) and the [browser checklist](BROWSER_CHECKLIST.md).
