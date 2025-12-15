# 🔐 FastAPI Authentication Service (Production-Ready)

A **production-grade authentication and authorization service** built with **FastAPI**, **PostgreSQL**, and **Async SQLAlchemy**.

This project demonstrates how modern backend systems handle **secure authentication**, **token lifecycle management**, and **role-based access control** using patterns commonly found in real production systems—not toy examples or tutorials.

It can be used both as:
- a **complete authentication service**
- a **production-oriented scaffold** to build larger systems on top of

---

## 🚀 Key Features

### Authentication & Authorization
- User **registration** and **login**
- **JWT access tokens** for API authentication
- **Opaque refresh tokens** (secure, hashed, stored in DB)
- **Refresh token rotation** to prevent replay attacks
- **Logout with refresh token revocation**
- **Role-Based Access Control (RBAC)** with admin-only routes

### Security & Reliability
- Password hashing using **bcrypt**
- Secure password reset flow using **time-limited JWT links**
- Short-lived access tokens + long-lived refresh tokens
- Protection against stale, leaked, or reused refresh tokens
- Proper **timezone-aware datetime handling**

### Developer & Production Readiness
- **Async SQLAlchemy** with `asyncpg` for high concurrency
- **Alembic migrations** (fully configured)
- **Docker & Docker Compose** for local development
- Ready for **Nginx reverse proxy + HTTPS**
- **Pytest integration tests** for authentication flows
- Clean OpenAPI / Swagger documentation with secured routes

---

## 🧱 System Architecture (High Level)

```
Client (Web / Mobile)
        |
        v
FastAPI (Auth APIs)
        |
        v
PostgreSQL
(Users, Roles, Refresh Tokens)
```

- Access tokens are **stateless and short-lived**
- Refresh tokens are **hashed**, **stored**, **rotated**, and **revoked**
- Authorization checks are enforced using FastAPI dependencies

---

## 🛠️ Tech Stack

| Layer | Technology |
|-----|-----------|
| API Framework | FastAPI |
| ORM | SQLAlchemy (Async) |
| Database | PostgreSQL |
| Driver | asyncpg |
| Migrations | Alembic |
| Auth | JWT + Opaque Refresh Tokens |
| Containerization | Docker & Docker Compose |
| Testing | Pytest + HTTPX |
| Reverse Proxy (Optional) | Nginx |

---

## 📦 Running the Project (Local Development)

### Prerequisites
- Docker
- Docker Compose

### 1️⃣ Environment Setup

```bash
cp .env.example .env
```

Update at minimum:
- `SECRET_KEY`
- `DATABASE_URL`

### 2️⃣ Start the Services

```bash
docker-compose up --build
```

- API: http://localhost:8000
- Swagger UI: http://localhost:8000/docs

---

## 🗄️ Database Migrations (Alembic)

Create a new migration:
```bash
docker-compose exec web alembic revision --autogenerate -m "initial migration"
```

Apply migrations:
```bash
docker-compose exec web alembic upgrade head
```

---

## 🧪 Running Tests

```bash
docker-compose exec web pytest
```

---

## 🧠 Why This Project Matters

Most authentication tutorials stop at *“login works”*.  
This project focuses on **real-world backend problems** such as refresh token rotation, async ORM pitfalls, timezone bugs, and secure logout mechanisms.

---

## 🎯 Ideal Use Cases

- Backend / Python / FastAPI portfolio project
- Authentication service for SaaS or mobile apps
- Production-ready scaffold for larger systems
- System design & security interview discussions

---

## 📄 License

MIT License
