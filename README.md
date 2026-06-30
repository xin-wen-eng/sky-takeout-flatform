# Sky Takeout

REST API backend for a food delivery platform built with **FastAPI**, **SQLAlchemy**, and **PostgreSQL**.

Supports full admin management (employees, categories, dishes with flavor variants, orders) and user-facing flows (browsing, shopping cart, order submission).

## Stack

| Layer | Technology |
|-------|-----------|
| Framework | FastAPI + uvicorn |
| ORM | SQLAlchemy (pool_size=20) |
| Database | PostgreSQL 15 (Docker) |
| Auth | JWT via `python-jose` + bcrypt (`passlib`) |
| Storage | AWS S3 (dish images via `boto3`) |
| Validation | Pydantic v2 + `pydantic-settings` |

## Run Locally

```bash
docker compose up -d db
python -m venv venv && venv/bin/pip install -r requirements.txt
venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000
```

- Swagger UI: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

Default admin credentials: `admin` / `123456`

## Modules

### Employee Management

JWT-based login, CRUD operations, and status toggle for staff accounts.

- `POST /login` — authenticate and receive JWT token
- `POST / PUT / GET` — create, update, query employees
- `POST /status/{status}` — enable or disable employee accounts

![Employee Management](docs/screenshots/employee-management.svg)

### Category Management

Menu category CRUD with sorting and status control.

- `POST / PUT / DELETE` — full CRUD
- `GET /page` — paginated listing with filters
- `GET /list` — all active categories (user-facing)
- `POST /status/{status}` — toggle category visibility

![Category Management](docs/screenshots/category-management.svg)

### Dish Management

Dish CRUD with support for flavor variants (spice level, toppings, etc.).

- `POST / PUT / DELETE` — full CRUD with nested flavor data
- `GET /page` — admin paginated listing with category join
- `GET /list?categoryId=` — user-facing dish browsing by category
- `POST /status/{status}` — toggle on-sale / disabled

![Dish Management](docs/screenshots/dish-management.svg)

### Shopping Cart

User-side cart with add, subtract, list, and clear operations.

- `POST /add` — add dish to cart (auto-increment if exists)
- `POST /sub` — decrement or remove item
- `GET /list` — view current cart contents
- `DELETE /clean` — clear entire cart

![Shopping Cart](docs/screenshots/shopping-cart.svg)

### Order Management

Order submission from cart, history queries, payment processing, and admin search.

- `POST /submit` — create order from cart items
- `GET /historyOrders` — paginated order history with nested details
- `GET /orderDetail/{id}` — single order with line items
- `PUT /payment` — process payment
- `GET /conditionSearch` — admin order search with filters

![Order Management](docs/screenshots/order-management.svg)

### Shop Status

Global shop open/close toggle affecting user-side availability.

- `PUT /admin/shop/{status}` — set shop open (1) or closed (0)
- `GET /admin/shop/status` — admin status check
- `GET /user/shop/status` — user-side status check

![Shop Status](docs/screenshots/shop-status.svg)

## API Overview

All endpoints are prefixed with `/api/v1`. Admin endpoints require `Authorization: Bearer <token>`. User endpoints use `X-User-Id` header (in place of WeChat OAuth).

| Module | Admin Endpoints | User Endpoints |
|--------|:-:|:-:|
| Employee | 6 | — |
| Category | 6 | 1 |
| Dish | 6 | 1 |
| Shopping Cart | — | 4 |
| Order | 1 | 4 |
| Shop Status | 2 | 1 |
| Upload (S3) | 1 | — |
| **Total** | **22** | **11** |

## Project Structure

```
app/
├── api/
│   ├── deps.py              # Dependency injection (DB session, auth)
│   └── v1/                  # Route handlers per module
│       ├── employee.py
│       ├── category.py
│       ├── dish.py
│       ├── shopping_cart.py
│       ├── order.py
│       ├── shop.py
│       └── upload.py
├── core/
│   ├── config.py            # Pydantic settings (.env)
│   ├── database.py          # SQLAlchemy engine + session
│   └── security.py          # JWT + bcrypt helpers
├── models/                  # SQLAlchemy ORM models
├── schemas/                 # Pydantic request/response schemas
└── main.py                  # App factory + router registration
```

## Notes

- Tables are auto-created on startup via `Base.metadata.create_all()`. Use Alembic for production migrations.
- User endpoints use `X-User-Id` header in place of WeChat OAuth for local development.
- Dish images are uploaded to AWS S3 via the `/admin/upload` endpoint.
