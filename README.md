# Sales Analytics API

A Django REST Framework API for sales analytics with customer, product, and order management.

## Features

- ✅ Customer management
- ✅ Product catalog
- ✅ Order processing with nested items
- ✅ Sales analytics dashboard
- ✅ Top customers and products reports
- ✅ Date range filtering for analytics
- ✅ JWT Authentication
- ✅ PostgreSQL database
- ✅ Comprehensive testing

## API Endpoints

### Authentication
- `POST /api/token/` - Get JWT token
- `POST /api/token/refresh/` - Refresh JWT token

### Customers
- `GET /api/customers/` - List customers
- `POST /api/customers/` - Create customer
- `GET /api/customers/{id}/` - Get customer details
- `PUT /api/customers/{id}/` - Update customer
- `DELETE /api/customers/{id}/` - Delete customer

### Products
- `GET /api/products/` - List products
- `POST /api/products/` - Create product
- `GET /api/products/{id}/` - Get product details
- `PUT /api/products/{id}/` - Update product
- `DELETE /api/products/{id}/` - Delete product

### Orders
- `GET /api/orders/` - List orders (includes nested items and total price)
- `POST /api/orders/` - Create order (with nested items)
- `GET /api/orders/{id}/` - Get order details
- `PUT /api/orders/{id}/` - Update order
- `DELETE /api/orders/{id}/` - Delete order

### Analytics
- `GET /api/analytics/sales-summary/` - Get overall sales metrics
- `GET /api/analytics/top-customers/` - Get top 5 customers by spending
- `GET /api/analytics/top-products/` - Get top 5 products by quantity sold

### Date Range Filtering
Add query parameters to analytics endpoints:
- `?from=2024-01-01` - Filter from date
- `?to=2024-12-31` - Filter to date

## Setup Instructions

1. **Clone and setup environment**
```bash
git clone <repository-url>
cd sales_api
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate