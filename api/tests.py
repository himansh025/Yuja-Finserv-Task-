from django.test import TestCase
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from rest_framework import status
from decimal import Decimal
from datetime import datetime, timedelta
from .models import Customer, Product, Order, OrderItem


class AnalyticsTestCase(TestCase):
    """Test case for analytics endpoints."""
    
    def setUp(self):
        """Set up test data and authentication."""
        # Create test user
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        
        # Create API client and authenticate
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)
        
        # Create test customers
        self.customer1 = Customer.objects.create(
            name='John Doe',
            email='john@example.com'
        )
        self.customer2 = Customer.objects.create(
            name='Jane Smith',
            email='jane@example.com'
        )
        
        # Create test products
        self.product1 = Product.objects.create(
            name='Laptop',
            price=Decimal('999.99')
        )
        self.product2 = Product.objects.create(
            name='Mouse',
            price=Decimal('29.99')
        )
        self.product3 = Product.objects.create(
            name='Keyboard',
            price=Decimal('79.99')
        )
        
        # Create test orders
        self.order1 = Order.objects.create(customer=self.customer1)
        OrderItem.objects.create(
            order=self.order1,
            product=self.product1,
            quantity=2
        )
        OrderItem.objects.create(
            order=self.order1,
            product=self.product2,
            quantity=1
        )
        
        self.order2 = Order.objects.create(customer=self.customer2)
        OrderItem.objects.create(
            order=self.order2,
            product=self.product2,
            quantity=3
        )
        
        self.order3 = Order.objects.create(customer=self.customer1)
        OrderItem.objects.create(
            order=self.order3,
            product=self.product3,
            quantity=1
        )
    
    def test_sales_summary(self):
        """Test sales summary endpoint."""
        response = self.client.get('/api/analytics/sales-summary/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('total_sales', response.data)
        self.assertIn('total_orders', response.data)
        self.assertIn('total_customers', response.data)
        self.assertIn('total_products_sold', response.data)
        
        # Check calculations
        # Order 1: (999.99 * 2) + (29.99 * 1) = 2029.97
        # Order 2: (29.99 * 3) = 89.97
        # Order 3: (79.99 * 1) = 79.99
        # Total: 2199.93
        self.assertEqual(response.data['total_sales'], '2199.93')
        self.assertEqual(response.data['total_orders'], 3)
        self.assertEqual(response.data['total_customers'], 2)
        self.assertEqual(response.data['total_products_sold'], 7)  # 2 + 1 + 3 + 1
    
    def test_top_customers(self):
        """Test top customers endpoint."""
        response = self.client.get('/api/analytics/top-customers/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIsInstance(response.data, list)
        self.assertGreater(len(response.data), 0)
        
        # Check first customer (John Doe should be top)
        top_customer = response.data[0]
        self.assertEqual(top_customer['customer_name'], 'John Doe')
        self.assertEqual(top_customer['customer_email'], 'john@example.com')
        # John's total: 2029.97 + 79.99 = 2109.96
        self.assertEqual(top_customer['total_spent'], '2109.96')
        self.assertEqual(top_customer['order_count'], 2)
    
    def test_top_products(self):
        """Test top products endpoint."""
        response = self.client.get('/api/analytics/top-products/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIsInstance(response.data, list)
        self.assertGreater(len(response.data), 0)
        
        # Check that products are ordered by quantity sold
        # Mouse: 4 units (1 + 3)
        # Laptop: 2 units
        # Keyboard: 1 unit
        self.assertEqual(response.data[0]['product_name'], 'Mouse')
        self.assertEqual(response.data[0]['total_quantity_sold'], 4)
    
    def test_date_filtering(self):
        """Test date range filtering in analytics."""
        # Get today's date
        today = datetime.now().date()
        tomorrow = today + timedelta(days=1)
        yesterday = today - timedelta(days=1)
        
        # Test with future date range (should return empty results)
        response = self.client.get(
            f'/api/analytics/sales-summary/?from={tomorrow}&to={tomorrow}'
        )
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['total_orders'], 0)
    
    def test_authentication_required(self):
        """Test that endpoints require authentication."""
        # Create unauthenticated client
        unauth_client = APIClient()
        
        response = unauth_client.get('/api/analytics/sales-summary/')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class CustomerAPITestCase(TestCase):
    """Test case for Customer CRUD operations."""
    
    def setUp(self):
        """Set up test user and client."""
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)
    
    def test_create_customer(self):
        """Test creating a customer."""
        data = {
            'name': 'Test Customer',
            'email': 'test@example.com'
        }
        response = self.client.post('/api/customers/', data)
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Customer.objects.count(), 1)
        self.assertEqual(Customer.objects.get().name, 'Test Customer')
    
    def test_unique_email_constraint(self):
        """Test that email must be unique."""
        Customer.objects.create(name='Existing', email='test@example.com')
        
        data = {
            'name': 'New Customer',
            'email': 'test@example.com'
        }
        response = self.client.post('/api/customers/', data)
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class OrderAPITestCase(TestCase):
    """Test case for Order CRUD operations."""
    
    def setUp(self):
        """Set up test user and data."""
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)
        
        self.customer = Customer.objects.create(
            name='Test Customer',
            email='test@example.com'
        )
        self.product = Product.objects.create(
            name='Test Product',
            price=Decimal('99.99')
        )
    
    def test_create_order_with_items(self):
        """Test creating an order with nested items."""
        data = {
            'customer': self.customer.id,
            'items': [
                {
                    'product': self.product.id,
                    'quantity': 2
                }
            ]
        }
        response = self.client.post('/api/orders/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Order.objects.count(), 1)
        self.assertEqual(OrderItem.objects.count(), 1)
        self.assertIn('total_price', response.data)
    
    def test_order_must_have_items(self):
        """Test that order must have at least one item."""
        data = {
            'customer': self.customer.id,
            'items': []
        }
        response = self.client.post('/api/orders/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_quantity_validation(self):
        """Test that quantity must be >= 1."""
        data = {
            'customer': self.customer.id,
            'items': [
                {
                    'product': self.product.id,
                    'quantity': 0
                }
            ]
        }
        response = self.client.post('/api/orders/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)