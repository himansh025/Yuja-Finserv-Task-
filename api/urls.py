from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    CustomerViewSet,
    ProductViewSet,
    OrderViewSet,
    sales_summary,
    top_customers,
    top_products
)

# Create router and register viewsets
router = DefaultRouter()
router.register(r'customers', CustomerViewSet, basename='customer')
router.register(r'products', ProductViewSet, basename='product')
router.register(r'orders', OrderViewSet, basename='order')

# Define URL patterns
urlpatterns = [
    # Router URLs (includes CRUD endpoints)
    path('', include(router.urls)),
    
    # Analytics endpoints
    path('analytics/sales-summary/', sales_summary, name='sales-summary'),
    path('analytics/top-customers/', top_customers, name='top-customers'),
    path('analytics/top-products/', top_products, name='top-products'),
]