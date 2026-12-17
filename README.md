# 🏨 Hotel Booking API

A backend application for a hotel booking service featuring an asynchronous architecture, background tasks, caching, and containerization. Developed as part of a Python backend development course.

## 🚀 Key Features

* **Authentication and Authorization:** User registration, login via JWT tokens (HTTP-only cookies), and role-based access control.
* **Hotel and Room Management:** Search for hotels by location and check-in/check-out dates, filter available rooms, and verify room availability.
* **Booking System:** Create, view, and cancel bookings with date-overlap validation.
* **Background and Scheduled Tasks:** Sending email notifications and image processing via Celery, with periodic tasks handled by Celery Beat.
* **Caching:** Accelerating responses for frequent requests using Redis.
* **Testing:** Integration and unit tests running against a separate test database.

---

## 🛠 Tech Stack

* **Language & Framework:** Python 3.12, FastAPI, Uvicorn
* **Database & ORM:** PostgreSQL 17, SQLAlchemy (Async), Alembic (migrations)
* **Message Broker & Cache:** Redis 8, Celery, Celery Beat
* **Web Server & Containerization:** Nginx, Docker, Docker Compose
* **Testing & Code Quality:** Pytest, Pytest-asyncio, Pyright

---

## 📂 Project Structure

```text
├── src/                # Application source code (routers, models, schemas, repositories, services, Celery tasks)
├── tests/              # Automated tests (pytest)
├── static/             # Static files and uploaded images
├── Dockerfile          # Instructions for building the application Docker image
├── docker-compose.yml  # Service orchestration (Backend, PostgreSQL, Redis, Celery, Nginx)
├── nginx.conf          # Nginx reverse proxy configuration
├── alembic.ini         # Database migration configuration
└── requirements.txt    # Project dependencies
```

---

## 🐳 Running the Project with Docker

### 1. Clone the repository
```bash
git clone https://github.com
cd Educational_project
```

### 2. Configure environment variables
Create a `.env` file in the root directory (using `.env-test` as a template) and specify your database connection settings, Redis configuration, and secret keys:

```env
MODE=PROD

DB_HOST=booking_db
DB_PORT=5432
DB_USER=postgres
DB_PASS=your_secure_password
DB_NAME=booking

REDIS_HOST=booking_cache
REDIS_PORT=6379

JWT_SECRET_KEY=your_jwt_secret_key
JWT_ALGORITHM=HS256
```

### 3. Build and run containers

Start the database service:

Line continuation characters:
For Windows - `` ` ``
For Linux - `\`

```bash
docker run --name booking_db \
    -p 127.0.0.1:<your_port>:5432 \
    -e POSTGRES_USER=alex \
    -e POSTGRES_PASSWORD=******* \
    -e POSTGRES_DB=booking \
    --network=myNetwork \
    --volume pg-booking-data:/var/lib/postgresql/data \
    -d postgres:17.7
```

Start the Redis service:

```bash
docker run --name booking_cache \
    -p <your_port>:6379 \
    --network=myNetwork \
    -d redis:8
```

Start the Nginx service:

```bash
docker run --name booking_nginx \
    -v ./nginx.conf:/etc/nginx/nginx.conf \
    -v /etc/letsencrypt:/etc/letsencrypt \
    -v /var/lib/letsencrypt:/var/lib/letsencrypt \
    --network=myNetwork \
    -d -p 443:443 nginx
```

Start the FastAPI Backend, Celery Worker & Beat services in a single command using Docker Compose:

```bash
docker-compose up --build -d
```

Once started, the following containers will be running:
* **FastAPI Backend** — core application API
* **PostgreSQL** — primary database (Alembic migrations are applied automatically on startup via `entrypoint.sh`)
* **Redis** — cache and message broker for Celery
* **Celery Worker & Beat** — background and periodic task processor
* **Nginx** — reverse proxy server

### 4. Access API documentation
Once running, interactive Swagger documentation will be available in your browser at:
* `http://localhost/docs` (via Nginx) or `http://localhost:8000/docs`

---

## 🧪 Running Tests

To run the test suite, execute:

```bash
docker compose run --rm -e MODE=TEST services_booking_back pytest
```
