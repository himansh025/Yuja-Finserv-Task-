from rest_framework import viewsets, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Sum, Count, F, DecimalField
from django.db.models.functions import Coalesce
from datetime import datetime
from .models import Customer, Product, Order, OrderItem
from .serializers import (
    CustomerSerializer,
    ProductSerializer,
    OrderSerializer,
    OrderListSerializer
)


class CustomerViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Customer CRUD operations.
    Supports: GET, POST, PUT, PATCH, DELETE
    """
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer
    permission_classes = [IsAuthenticated]


class ProductViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Product CRUD operations.
    Supports: GET, POST, PUT, PATCH, DELETE
    """
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [IsAuthenticated]


class OrderViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Order CRUD operations with nested items.
    Supports: GET, POST, PUT, PATCH, DELETE
    Optimized with select_related and prefetch_related.
    """
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """Optimize query with related data."""
        return Order.objects.select_related('customer').prefetch_related(
            'items__product'
        ).all()

    def get_serializer_class(self):
        """Use different serializers for list and detail views."""
        if self.action == 'list':
            return OrderListSerializer
        return OrderSerializer


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def sales_summary(request):
    """
    Get overall sales summary with optional date filtering.
    Query params: ?from=YYYY-MM-DD&to=YYYY-MM-DD
    
    Returns:
        - total_sales: Total revenue
        - total_orders: Number of orders
        - total_customers: Unique customers who made orders
        - total_products_sold: Total quantity of products sold
    """
    # Get date filters
    date_from = request.query_params.get('from')
    date_to = request.query_params.get('to')
    
    # Base queryset
    orders = Order.objects.all()
    
    # Apply date filters
    orders = apply_date_filters(orders, date_from, date_to)
    
    if not orders.exists():
        return Response({
            'total_sales': '0.00',
            'total_orders': 0,
            'total_customers': 0,
            'total_products_sold': 0
        })
    
    # Calculate metrics with optimized queries
    order_items = OrderItem.objects.filter(order__in=orders).select_related('product')
    
    total_sales = sum(
        float(item.product.price) * item.quantity 
        for item in order_items
    )
    
    total_orders = orders.count()
    total_customers = orders.values('customer').distinct().count()
    total_products_sold = order_items.aggregate(
        total=Coalesce(Sum('quantity'), 0)
    )['total']
    
    return Response({
        'total_sales': f'{total_sales:.2f}',
        'total_orders': total_orders,
        'total_customers': total_customers,
        'total_products_sold': total_products_sold
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def top_customers(request):
    """
    Get top 5 customers by total purchase amount.
    Query params: ?from=YYYY-MM-DD&to=YYYY-MM-DD
    
    Returns list of customers with:
        - customer_id
        - customer_name
        - customer_email
        - total_spent
        - order_count
    """
    # Get date filters
    date_from = request.query_params.get('from')
    date_to = request.query_params.get('to')
    
    # Base queryset
    orders = Order.objects.all()
    
    # Apply date filters
    orders = apply_date_filters(orders, date_from, date_to)
    
    # Get order items for filtered orders
    order_items = OrderItem.objects.filter(
        order__in=orders
    ).select_related('product', 'order__customer')
    
    # Calculate spending per customer
    customer_spending = {}
    for item in order_items:
        customer_id = item.order.customer.id
        if customer_id not in customer_spending:
            customer_spending[customer_id] = {
                'customer': item.order.customer,
                'total_spent': 0,
                'orders': set()
            }
        customer_spending[customer_id]['total_spent'] += float(item.product.price) * item.quantity
        customer_spending[customer_id]['orders'].add(item.order.id)
    
    # Convert to list and sort
    top_customers_list = [
        {
            'customer_id': data['customer'].id,
            'customer_name': data['customer'].name,
            'customer_email': data['customer'].email,
            'total_spent': f"{data['total_spent']:.2f}",
            'order_count': len(data['orders'])
        }
        for customer_id, data in customer_spending.items()
    ]
    
    # Sort by total spent and get top 5
    top_customers_list.sort(key=lambda x: float(x['total_spent']), reverse=True)
    
    return Response(top_customers_list[:5])


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def top_products(request):
    """
    Get top 5 most sold products by quantity.
    Query params: ?from=YYYY-MM-DD&to=YYYY-MM-DD
    
    Returns list of products with:
        - product_id
        - product_name
        - product_price
        - total_quantity_sold
        - total_revenue
    """
    # Get date filters
    date_from = request.query_params.get('from')
    date_to = request.query_params.get('to')
    
    # Base queryset with date filters
    order_items = OrderItem.objects.select_related('product', 'order')
    
    # Apply date filters through order
    if date_from:
        try:
            date_from_parsed = datetime.strptime(date_from, '%Y-%m-%d').date()
            order_items = order_items.filter(order__order_date__date__gte=date_from_parsed)
        except ValueError:
            return Response(
                {'error': 'Invalid from date format. Use YYYY-MM-DD'},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    if date_to:
        try:
            date_to_parsed = datetime.strptime(date_to, '%Y-%m-%d').date()
            order_items = order_items.filter(order__order_date__date__lte=date_to_parsed)
        except ValueError:
            return Response(
                {'error': 'Invalid to date format. Use YYYY-MM-DD'},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    # Aggregate by product
    products = order_items.values(
        'product__id',
        'product__name',
        'product__price'
    ).annotate(
        total_quantity_sold=Sum('quantity'),
        total_revenue=Sum(
            F('quantity') * F('product__price'),
            output_field=DecimalField(max_digits=12, decimal_places=2)
        )
    ).order_by('-total_quantity_sold')[:5]
    
    # Format response
    result = [
        {
            'product_id': product['product__id'],
            'product_name': product['product__name'],
            'product_price': f"{product['product__price']:.2f}",
            'total_quantity_sold': product['total_quantity_sold'] or 0,
            'total_revenue': f"{product['total_revenue'] or 0:.2f}"
        }
        for product in products
    ]
    
    return Response(result)


def apply_date_filters(queryset, date_from, date_to):
    """
    Helper function to apply date filters to queryset.
    
    Args:
        queryset: Django queryset to filter
        date_from: Start date string (YYYY-MM-DD)
        date_to: End date string (YYYY-MM-DD)
    
    Returns:
        Filtered queryset
    """
    if date_from:
        try:
            date_from_parsed = datetime.strptime(date_from, '%Y-%m-%d').date()
            queryset = queryset.filter(order_date__date__gte=date_from_parsed)
        except ValueError:
            pass  # Invalid date format, skip filter
    
    if date_to:
        try:
            date_to_parsed = datetime.strptime(date_to, '%Y-%m-%d').date()
            queryset = queryset.filter(order_date__date__lte=date_to_parsed)
        except ValueError:
            pass  # Invalid date format, skip filter
    
    return queryset