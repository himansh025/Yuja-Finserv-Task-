# Sales Analytics API
A complete Django REST Framework API for sales analytics with JWT authentication, featuring customer management, product catalog, order processing, and advanced analytics.

# 
## 🚀 Features
JWT Authentication - Secure API access

CRUD Operations - Customers, Products, Orders

Advanced Analytics - Sales summary, top customers, top products

Date Filtering - Analytics with date ranges

RESTful API - Clean, standardized endpoints

Admin Interface - Django admin for data management

SQLite Database - Easy setup and development

# 
# 📋 API Endpoints

## Authentication

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/token/` | Get JWT tokens |
| POST | `/api/token/refresh/` | Refresh access token |

## Customers

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/customers/` | List all customers |
| POST | `/api/customers/` | Create new customer |
| GET | `/api/customers/{id}/` | Get customer by ID |
| PUT | `/api/customers/{id}/` | Update customer |
| DELETE | `/api/customers/{id}/` | Delete customer |

## Products

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/products/` | List all products |
| POST | `/api/products/` | Create new product |
| GET | `/api/products/{id}/` | Get product by ID |
| PUT | `/api/products/{id}/` | Update product |
| DELETE | `/api/products/{id}/` | Delete product |

## Orders

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/orders/` | List all orders |
| POST | `/api/orders/` | Create new order (with items) |
| GET | `/api/orders/{id}/` | Get order by ID |
| PUT | `/api/orders/{id}/` | Update order |
| DELETE | `/api/orders/{id}/` | Delete order |

## Analytics

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/analytics/sales-summary/` | Overall sales metrics |
| GET | `/api/analytics/top-customers/` | Top 5 customers by spending |
| GET | `/api/analytics/top-products/` | Top 5 products by quantity |

---

# 🛠️ Installation & Setup

## Prerequisites

- Python 3.8+
- pip (Python package manager)

## Step 1: Clone and Setup

```bash
# Navigate to project directory
cd Yuja-Finserv-Task-

# Create virtual environment (Windows)
python -m venv venv

# Activate virtual environment (Windows)
venv\Scripts\activate

# For macOS/Linux:
# python3 -m venv venv
# source venv/bin/activate
```

## Step 2: Install Dependencies

```bash
# Install required packages
pip install -r requirements.txt
```

## Step 3: Database Setup

```bash
# Create database migrations
python manage.py makemigrations

# Apply migrations to database
python manage.py migrate

# Create superuser (follow prompts)
python manage.py createsuperuser
```

**Superuser Credentials:**
- Username: `admin`
- Password: `admin123`

## Step 4: Load Sample Data

```bash
# Load sample customers, products, and orders
python manage.py shell -c "exec(open('api/load_sample_data.py').read())"
```

## Step 5: Start Development Server

```bash
# Run the development server
python manage.py runserver
```

The API will be available at: **http://127.0.0.1:8000/**

---

# 📊 Sample Data Loaded

After running the sample data script, you'll have:

- **5 Customers** (John Doe, Jane Smith, Bob Johnson, etc.)
- **8 Products** (Laptop, Mouse, Keyboard, Monitor, etc.)
- **8 Orders** with various items and quantities

---



# 📈 Analytics Examples

## Sales Summary

**Endpoint:** `GET /api/analytics/sales-summary/`

**Response:**

```json
{
  "total_sales": "8459.84",
  "total_orders": 8,
  "total_customers": 5,
  "total_products_sold": 43
}
```

## Top Customers

**Endpoint:** `GET /api/analytics/top-customers/`

**Response:**

```json
[
  {
    "customer_id": 1,
    "customer_name": "John Doe",
    "customer_email": "john@example.com",
    "total_spent": "2109.96",
    "order_count": 2
  }
]
```

## Date Filtering

Add query parameters for date ranges:

```bash
# Get sales for specific date range
curl -H "Authorization: Bearer YOUR_TOKEN" \
  "http://127.0.0.1:8000/api/analytics/sales-summary/?from=2024-01-01&to=2024-12-31"
```

---

# 🗄️ Database Models

- **Customer:** name, email, joined_date
- **Product:** name, price
- **Order:** customer (ForeignKey), order_date
- **OrderItem:** order, product, quantity

---

# 🌐 Web Interfaces

## Django Admin

- **URL:** http://127.0.0.1:8000/admin/
- **Credentials:** Use your superuser credentials
- **Features:** Full CRUD operations for all models

## API Browser

- **URL:** http://127.0.0.1:8000/api/
- **Features:** Browseable API interface (login required)

---


# 📁 Project Structure

```
Yuja-Finserv-Task/
├── manage.py                 # Django management script
├── requirements.txt          # Python dependencies
├── sale_apis/               # Project configuration
│   ├── settings.py          # Django settings
│   ├── urls.py              # Main URL routing
│   └── wsgi.py              # WSGI configuration
└── api/                     # API application
    ├── models.py            # Database models
    ├── serializers.py       # API serializers
    ├── views.py             # API views and logic
    ├── urls.py              # API URL routes
    ├── admin.py             # Django admin configuration
    ├── tests.py             # Unit tests
    └── load_sample_data.py  # Sample data loader
```

---

# 🧪 Running Tests

```bash
# Run all tests
python manage.py test

# Run specific test case
python manage.py test api.tests.AnalyticsTestCase
```

---

# 📝 API Documentation

## Request/Response Examples

### Create Customer

**Request:**

```json
POST /api/customers/
{
  "name": "Alice Johnson",
  "email": "alice@example.com"
}
```

**Response: 201 Created**

```json
{
  "id": 6,
  "name": "Alice Johnson",
  "email": "alice@example.com",
  "joined_on": "2024-12-08T10:30:00Z"
}
```

### Create Order with Items

**Request:**

```json
POST /api/orders/
{
  "customer": 1,
  "items": [
    {
      "product": 1,
      "quantity": 2
    },
    {
      "product": 2, 
      "quantity": 1
    }
  ]
}
```

**Response: 201 Created**

```json
{
  "id": 9,
  "customer": 1,
  "customer_name": "John Doe",
  "order_date": "2024-12-08T10:35:00Z",
  "total_price": "2029.97",
  "items": [
    {
      "id": 25,
      "product": 1,
      "product_name": "Laptop",
      "product_price": "999.99",
      "quantity": 2,
      "subtotal": "1999.98"
    }
  ]
}
```

---

