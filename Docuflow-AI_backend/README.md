# DocuFlow AI

### Enterprise Document Processing Backend | FastAPI · PostgreSQL · SQLAlchemy · JWT

A hands-on, modular Python backend built to demonstrate how an enterprise application handles **document metadata, user accounts, database persistence, and authentication**. It is designed to grow into an AI-ready platform for document processing, retrieval-augmented generation (RAG), and agent workflows.

> **Project status:** Actively under development. Core document APIs and PostgreSQL integration are built; user registration has been verified. JWT login and additional production features are being completed and tested milestone by milestone.

## Architecture at a glance

```text
Client / Swagger UI
       |
       v
FastAPI (app/main.py)
       |
       +--> API Routers (app/api/v1/routes/)
       |         |-- health.py
       |         |-- documents.py
       |         `-- auth.py
       |               |
       v               v
Pydantic Schemas   Services (app/services/)
                          |
                    Repositories (app/repositories/)
                          |
                 SQLAlchemy AsyncSession
                          |
                     asyncpg driver
                          |
                       PostgreSQL

Cross-cutting: app/core/config.py (settings),
               app/core/security.py (password hashing / JWT)
Schema changes: Alembic migrations
```

**Request lifecycle:** Client → Router → Input validation → Service → Repository → PostgreSQL → Response validation → JSON.

### Application flow mind map

![DocuFlow AI backend architecture mind map](./DocuFlow%20AI%20Backend%20Flow%20Infographic.png)

## Features

| Area | Functionality | Progress |
| --- | --- | --- |
| API foundation | FastAPI, versioned routers, Swagger/OpenAPI, health endpoint | Implemented |
| Document metadata | Create, list, and retrieve document *records* | Implemented |
| Database | PostgreSQL, asynchronous SQLAlchemy, `asyncpg`, dependency-injected sessions | Implemented |
| Schema management | Alembic baseline and schema migrations | Implemented |
| User registration | Validation, unique email, Argon2 password hashing, database persistence | Verified |
| Login | Credential verification and JWT issuance | In progress / verify locally |
| Access control | Validate JWT and restrict documents by authenticated user | Planned |
| File handling | Secure PDF upload, validation, storage | Planned |
| Background processing | Redis, Celery, job tracking and retries | Planned |
| Live updates | Server-Sent Events (SSE) | Planned |
| Operations | Automated integration tests, observability, Docker Compose, deployment | Planned |
| AI integration | Embeddings, semantic retrieval, RAG, LLMs, agents | Future extension |

**Note:** The document POST API currently creates **metadata records**. It does not upload PDF bytes yet.

## Tech stack

- **Language & framework:** Python 3.12, FastAPI, Uvicorn, Pydantic
- **Database:** PostgreSQL, SQLAlchemy 2.x (async ORM), asyncpg
- **Migrations:** Alembic
- **Security:** Argon2 password hashing with `pwdlib`; PyJWT for token work
- **Configuration:** Pydantic Settings and local `.env` file
- **Testing:** pytest, HTTPX / FastAPI TestClient (test suite being expanded)
- **Planned:** Redis, Celery, SSE, Docker, RAG components

## Project structure

```text
DocuFlow-AI-Backend/
├── app/
│   ├── api/v1/routes/         # HTTP endpoints: health, documents, auth
│   ├── core/                  # Configuration and security helpers
│   ├── db/                    # SQLAlchemy engine, sessions, declarative Base
│   ├── models/                # ORM classes: Document and User
│   ├── repositories/          # Database queries
│   ├── schemas/               # Pydantic request/response models
│   ├── services/              # Business logic and orchestration
│   └── main.py                # FastAPI application and router registration
├── alembic/                   # Version-controlled database migrations
├── tests/                     # API/unit tests
├── alembic.ini
├── requirements.txt
└── README.md
```

## Local setup (macOS)

### 1. Clone the repository and open the project

```bash
git clone https://github.com/skandikonda8/My-AI-Journey.git
cd My-AI-Journey/DocuFlow-AI-Backend
```

### 2. Create a Python environment and install dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

### 3. Configure PostgreSQL and environment settings

Start your local PostgreSQL instance. Create a project database and login role if needed, then create a local `.env` file in this project directory:

```dotenv
APP_NAME="DocuFlow AI Backend"
APP_ENV=development
DEBUG=false
DATABASE_URL=postgresql+asyncpg://YOUR_DB_USER:YOUR_DB_PASSWORD@localhost:5432/docuflow_db
JWT_SECRET_KEY=REPLACE_WITH_A_RANDOM_SECRET
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Generate a random local secret with:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Replace the placeholders with your **own local** database credentials and secret. Never commit `.env` or production credentials.

### 4. Apply database migrations

```bash
alembic upgrade head
```

### 5. Start the API

```bash
python -m uvicorn app.main:app --reload
```

Visit **http://127.0.0.1:8000/docs** for the interactive Swagger UI.

## API endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/` | Welcome response |
| `GET` | `/api/v1/health` | Basic application health check |
| `GET` | `/api/v1/documents` | List document metadata |
| `GET` | `/api/v1/documents/{document_id}` | Retrieve a document record |
| `POST` | `/api/v1/documents` | Create a document metadata record |
| `POST` | `/api/v1/auth/register` | Register a user with a hashed password |
| `POST` | `/api/v1/auth/login` | Verify credentials and issue JWT (verify local implementation) |

### Example — create a document record

```bash
curl -X POST http://127.0.0.1:8000/api/v1/documents \
  -H 'Content-Type: application/json' \
  -d '{"filename":"contract.pdf"}'
```

### Example — register a user

```bash
curl -X POST http://127.0.0.1:8000/api/v1/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"full_name":"Example User","email":"example@example.com","password":"ChooseYourOwnStrongPassword123!"}'
```

The registration response deliberately omits passwords and password hashes.

## Development and security notes

- **Passwords:** Store Argon2 hashes, never plaintext passwords.
- **JWT:** A signed JWT is not encrypted. Do not put secrets or sensitive information in its payload.
- **Authorization:** A successful login does **not** automatically grant access to every document. Per-user authorization is a separate upcoming milestone.
- **Database:** Manage schema changes with reviewed Alembic migrations, not by recreating production tables.
- **Secrets:** Keep `.env`, `.venv`, and private keys outside version control.
- **Testing:** Existing tests may need updates as endpoints transition from hardcoded data to PostgreSQL-backed storage.

## Roadmap

- [x] FastAPI project structure, routers, services, schemas
- [x] PostgreSQL integration and async ORM
- [x] Document repository and database-backed metadata endpoints
- [x] Alembic migrations
- [x] User registration and password hashing
- [ ] Complete and verify JWT authentication
- [ ] Authorization and user-owned documents
- [ ] Secure file uploads and storage
- [ ] Redis caching
- [ ] Celery background workers and task tracking
- [ ] SSE progress streaming
- [ ] Logging, middleware, CORS, and observability
- [ ] Integration testing, Docker Compose, and deployment
- [ ] Extend to embeddings, RAG, and AI agents

## Learning objective

This project is part of a hands-on AI Engineering journey. The goal is to understand **how requests travel from HTTP routes through business logic and asynchronous database operations**, and then reuse the same architecture for secure, production-style AI applications.

---

**Repository:** [My-AI-Journey](https://github.com/skandikonda8/My-AI-Journey)  
**Project:** DocuFlow AI — Enterprise Document Processing Backend
