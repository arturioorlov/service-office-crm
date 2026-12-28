# Service Office CRM

This local source edition includes a multilingual dashboard for service enquiries and an HTTP API. It retains the original enquiry intake, duplicate handling, status and note editing, revision conflict detection, session controls, login limits, and administrator and member roles.

## Dependencies and startup

Use Python 3.12 and a modern browser. SQLite mode uses the Python standard library. To use MariaDB, install the dependency listed in requirements-mariadb.txt and apply migrations/schema.sql to a new local database.

| Environment variable | Purpose |
| --- | --- |
| OFFICE_DB | Path to a new local SQLite database. Set this to choose SQLite. |
| OFFICE_CREDENTIALS_JSON | JSON object mapping account identifiers under example.invalid to user-supplied passphrases of 12–1024 characters. Required for the HTTP server. |
| OFFICE_BOOTSTRAP_ADMIN | One configured account to grant the administrator role when the database has no accounts. |
| OFFICE_PORT | Optional HTTP port. Defaults to 8000. |
| OFFICE_INGEST | Optional local directory for ready-to-import JSON files. Omit it to disable directory polling. |
| OFFICE_DB_USER, OFFICE_DB_PASSWORD, OFFICE_DB_NAME | Required when using MariaDB. |
| OFFICE_DB_PORT | Optional MariaDB port on loopback. Defaults to 3306. |

Set the environment variables privately. Start the service with python server.py serve and open http://127.0.0.1:8000/ or the port you configured. The service binds only to IPv4 loopback and expects that exact browser origin. Its session cookies use HttpOnly and SameSite on local HTTP. This setup is for local use and does not provide a hosted deployment configuration.

To grant another account access, add its credential to the environment, restart, and add the account and role from the dashboard while signed in as an administrator. Credentials stay out of the database. Session expiry and administrator-controlled revocation are handled by the CRM.

## Intake and migration

Use python server.py import with a filename or standard input for one JSON object. Required fields are reference, created_at with a timezone, locale (en, et, or ru), service (general, inspection, repair, installation, maintenance, or other), name, phone, location, and message. Incoming files in the optional intake directory use the reference as their filename stem. Repeated references do not overwrite an enquiry.

migrate_sqlite.py accepts a standalone SQLite snapshot and reconciles enquiry fields in a fresh MariaDB destination. Use synthetic or independently sanitized input. Access records, sessions, and login attempts are outside this migration.

## Package boundaries

The package includes the CRM application, database adapters, migrations, and dashboard source. Database files, records, logs, public website files, branding assets, deployment files, analytics, mailbox access, and hosted sign-in integrations are excluded. The account labels, service labels, dashboard widgets, and local authentication setup were adapted for this edition.
