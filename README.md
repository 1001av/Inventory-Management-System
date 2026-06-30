# 📦 InvenTrack — Inventory Management System

A professional-grade, full-stack inventory management system with product tracking, stock transaction logging, low-stock alerts, and supplier management.

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Django 5 + Django REST Framework |
| Auth | JWT (djangorestframework-simplejwt) |
| Database | SQLite |
| Frontend | Vue 3 (Composition API) + Vite |
| State Management | Pinia |
| Routing | Vue Router 4 |
| Styling | Tailwind CSS |
| HTTP Client | Axios (with auto-refresh interceptors) |
| Package/Env Manager | `uv` (backend), `npm` (frontend) |

---

## Features

- Full CRUD for Products, Categories, Suppliers, and Stock Transactions
- Append-only stock transaction ledger (immutable audit trail)
- Automatic stock level updates on every transaction, wrapped in atomic DB transactions with row locking to prevent race conditions
- Low-stock alerts via a dedicated `/low-stock/` endpoint and dashboard widget
- Dashboard summary stats: total products, low stock count, out of stock count, total stock value
- JWT authentication with automatic access-token refresh on the frontend
- Dynamic, extensible serializers — computed columns (e.g. `total_stock_value`) can be added without migrations, and clients can request specific fields via `?fields=`
- Search, filtering, and ordering on all list endpoints

---

## Database Schema

```mermaid
erDiagram
  Category ||--o{ Product : "has many"
  Supplier ||--o{ Product : "supplies"
  Product ||--o{ StockTransaction : "has many"
  User ||--o{ StockTransaction : "creates"
  Product {
    int id PK
    string name
    string sku UK
    text description
    decimal unit_price
    int quantity_in_stock
    int low_stock_threshold
    bool is_active
    int category_id FK
    int supplier_id FK
    datetime created_at
    datetime updated_at
  }
  Category {
    int id PK
    string name
    string slug UK
    text description
    datetime created_at
  }
  Supplier {
    int id PK
    string name
    string contact_name
    string email UK
    string phone
    text address
    bool is_active
    datetime created_at
  }
  StockTransaction {
    int id PK
    int product_id FK
    string transaction_type
    int quantity
    int quantity_before
    int quantity_after
    string reference_number
    text notes
    int created_by_id FK
    datetime created_at
  }
  User {
    int id PK
    string username
    string email
  }
```

### Relationships

- **Category → Product** (1:N) — a category can have many products; each product belongs to exactly one category (`on_delete=PROTECT`).
- **Supplier → Product** (1:N) — a supplier can supply many products; a product has at most one primary supplier (optional, `on_delete=PROTECT`).
- **Product → StockTransaction** (1:N) — every stock movement is an immutable, append-only ledger entry tied to a product.
- **User → StockTransaction** (1:N) — every transaction records who performed it via `created_by` (`on_delete=SET_NULL`).

---

## Project Structure

```
inventory_system/
├── backend/
│   ├── .env
│   ├── manage.py
│   ├── pyproject.toml
│   ├── core/
│   │   ├── settings.py
│   │   └── urls.py
│   └── inventory/
│       ├── models.py
│       ├── serializers.py
│       ├── mixins.py
│       ├── filters.py
│       ├── views.py
│       ├── urls.py
│       └── admin.py
└── frontend/
    ├── package.json
    ├── vite.config.js
    └── src/
        ├── api/axios.js
        ├── stores/
        │   ├── auth.js
        │   └── inventory.js
        ├── router/index.js
        ├── views/
        │   ├── LoginView.vue
        │   ├── AppLayout.vue
        │   ├── DashboardView.vue
        │   ├── ProductsView.vue
        │   ├── TransactionsView.vue
        │   └── SuppliersView.vue
        ├── components/
        │   ├── AppSidebar.vue
        │   ├── AppNavbar.vue
        │   ├── ProductModal.vue
        │   └── TransactionModal.vue
        ├── App.vue
        └── main.js
```

---

## Setup

### Backend

```bash
cd backend
uv venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
uv add django djangorestframework djangorestframework-simplejwt \
       django-cors-headers django-filter Pillow python-decouple

# Create .env (see Environment Variables section below)

python manage.py makemigrations inventory
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Backend runs at `http://127.0.0.1:8000`.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at `http://localhost:5173`.

---

## Environment Variables (`backend/.env`)

```ini
SECRET_KEY=your-django-secret-key
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
```

Generate a secret key:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/token/` | Obtain access + refresh JWT |
| POST | `/api/auth/token/refresh/` | Refresh access token |
| GET/POST | `/api/categories/` | List / create categories |
| GET/POST | `/api/suppliers/` | List / create suppliers |
| GET/POST | `/api/products/` | List / create products |
| GET | `/api/products/low-stock/` | Products at or below threshold |
| GET | `/api/products/summary/` | Dashboard stats |
| GET/POST | `/api/transactions/` | List / create stock transactions (append-only) |

All endpoints support `?search=`, `?ordering=`, and model-specific filters. `Product` list supports `?fields=` for dynamic field selection (see below).

---

## Dynamic Serializer Fields

`ProductReadSerializer` uses a `DynamicFieldsMixin`, allowing clients to request only the fields they need:

```
GET /api/products/?fields=id,name,sku,total_stock_value
```

To add a new computed column (e.g. `reorder_cost`) in the future, no migration is needed — just:

1. Add a `SerializerMethodField` to `ProductReadSerializer`
2. Implement the corresponding `get_<field_name>` method
3. Add the field name to `Meta.fields`

---

## Notes

- `StockTransaction` records are immutable — no `PUT`/`PATCH`/`DELETE` allowed at the HTTP method level, and Django Admin disables editing as well.
- Every transaction create operation locks the related product row (`select_for_update`) inside an atomic block to prevent race conditions under concurrent writes.
- JWT access tokens auto-refresh transparently on the frontend via an Axios response interceptor with request queuing.
