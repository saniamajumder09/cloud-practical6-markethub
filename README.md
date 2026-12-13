# MarketHub – Multi-Tenant Marketing Campaign Management SaaS

## 1. Project Overview

MarketHub is a containerised, multi-tenant Software as a Service (SaaS) application designed for marketing agencies to manage their campaigns.

The application provides tenant isolation, API-token authentication, and subscription-based campaign limits.

## 2. Technology Stack

- Python
- FastAPI
- SQLAlchemy
- SQLite
- Docker
- Docker Compose
- Git and GitHub

## 3. Architecture

The application uses a shared backend and database with logical tenant separation.

Each tenant has:
- A unique tenant ID
- An organisation name
- A subscription plan
- A securely hashed API token

Every campaign is associated with its owning tenant through `tenant_id`.

## 4. Subscription Plans

| Tenant | Plan | Campaign Limit |
|---|---|---:|
| Agency Alpha | Free | 3 |
| Agency Beta | Pro | 10 |

The API rejects campaign creation when a tenant reaches its plan limit.

## 5. Security and Tenant Isolation

- API-token authentication using HTTP Bearer tokens.
- API tokens are stored as SHA-256 hashes.
- Tenant identity is determined from the authenticated token.
- Campaign queries are filtered by tenant ID.
- Requests for another tenant's campaign return HTTP 404.
- Invalid authentication tokens return HTTP 401.
- Exceeding subscription limits returns HTTP 403.

## 6. Main API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Welcome endpoint |
| GET | `/health` | Health check |
| GET | `/api/campaigns` | List authenticated tenant's campaigns |
| POST | `/api/campaigns` | Create a campaign |
| GET | `/api/campaigns/{campaign_id}` | Retrieve a campaign |

Interactive API documentation is available at `/docs`.

## 7. Project Structure

```text
cloud-practical6-markethub/
├── app/
│   ├── __init__.py
│   ├── auth.py
│   ├── database.py
│   ├── main.py
│   ├── models.py
│   └── schemas.py
├── data/
├── evidence/
├── Dockerfile
├── docker-compose.yml
├── init_db.py
├── requirements.txt
├── .dockerignore
├── .gitignore
└── README.md
```

## 8. Running the Application

Requirements:
- Python
- Docker
- Docker Compose

Build and start the application:

```bash
docker compose build
docker compose up -d
```

Check the running container:

```bash
docker compose ps
```

Check application health:

```bash
curl http://127.0.0.1:8000/health
```

Open the API documentation:

`http://127.0.0.1:8000/docs`

Stop the application:

```bash
docker compose down
```

## 9. Demonstrated Test Results

| Test | Expected Result | Observed Result |
|---|---|---|
| Alpha campaign creation | HTTP 201 | Passed |
| Alpha Free limit | HTTP 403 after 3 campaigns | Passed |
| Beta campaign creation | HTTP 201 | Passed |
| Beta Pro limit | HTTP 403 after 10 campaigns | Passed |
| Cross-tenant access | HTTP 404 | Passed |
| Docker health check | HTTP 200 | Passed |
| Database persistence after restart | Existing data retained | Passed |

Final database counts:
- Agency Alpha: 3 campaigns
- Agency Beta: 10 campaigns

## 10. Data Persistence

Docker Compose mounts the host's `data/` directory into the container. This allows SQLite data to persist when the application container restarts.

## 11. Limitations and Future Improvements

- SQLite is used for this educational prototype; a production system could use PostgreSQL.
- Demo API tokens are intended only for coursework.
- Future versions could include a web dashboard, user management, billing integration, and campaign analytics.

## 12. Conclusion

MarketHub demonstrates a working multi-tenant SaaS application with API authentication, tenant isolation, subscription-based usage limits, container deployment, and persistent storage.

## 13. Practical Works 7–8 – Database Backup and Recovery

This practical extends MarketHub with a database backup and recovery process.

### Work completed

- Created a SQLite database backup.
- Verified backup integrity using SQLite PRAGMA integrity_check.
- Compared SHA-256 checksums.
- Simulated database data loss.
- Restored the database from the backup.
- Verified recovered data through the FastAPI application.

### Backup and restore scripts

Create a backup:

    ./scripts/backup.sh

Restore a backup:

    ./scripts/restore.sh ~/markethub-backups/markethub-backup.db

The restore script verifies the backup, preserves the existing database, restores the selected backup, and restarts the application.

### Experimental results

- Backup contained 18 campaigns across three tenants.
- Original five test campaigns were recovered.
- SQLite integrity check: Passed.
- SHA-256 comparison: Matched.
- Measured RPO window: 40 minutes 8 seconds.
- Measured RTO: 10 minutes 28 seconds.

The detailed practical report, including experimental evidence and screenshots, will be provided separately.
