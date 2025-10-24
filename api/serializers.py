from rest_framework import serializers
from .models import Customer, Product, Order, OrderItem
from decimal import Decimal


class CustomerSerializer(serializers.ModelSerializer):
    """Serializer for Customer model."""
    
    class Meta:
        model = Customer
        fields = ['id', 'name', 'email', 'joined_on']
        read_only_fields = ['id', 'joined_on']


class ProductSerializer(serializers.ModelSerializer):
    """Serializer for Product model."""
    
    class Meta:
        model = Product
        fields = ['id', 'name', 'price']
        read_only_fields = ['id']

    def validate_price(self, value):
        """Validate that price is positive."""
        if value <= 0:
            raise serializers.ValidationError("Price must be greater than 0.")
        return value


class OrderItemSerializer(serializers.ModelSerializer):
    """Serializer for OrderItem model."""
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_price = serializers.DecimalField(
        source='product.price',
        max_digits=10,
        decimal_places=2,
        read_only=True
    )
    subtotal = serializers.SerializerMethodField()

    class Meta:
        model = OrderItem
        fields = ['id', 'product', 'product_name', 'product_price', 'quantity', 'subtotal']
        read_only_fields = ['id']

    def get_subtotal(self, obj):
        """Calculate subtotal for the order item."""
        return obj.get_subtotal()

    def validate_quantity(self, value):
        """Validate that quantity is at least 1."""
        if value < 1:
            raise serializers.ValidationError("Quantity must be at least 1.")
        return value


class OrderSerializer(serializers.ModelSerializer):
    """Serializer for Order model with nested items."""
    items = OrderItemSerializer(many=True)
    customer_name = serializers.CharField(source='customer.name', read_only=True)
    customer_email = serializers.CharField(source='customer.email', read_only=True)
    total_price = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = [
            'id', 'customer', 'customer_name', 'customer_email',
            'order_date', 'items', 'total_price'
        ]
        read_only_fields = ['id', 'order_date']

    def get_total_price(self, obj):
        """Calculate total price of the order."""
        return obj.get_total_price()

    def validate_items(self, value):
        """Validate that order has at least one item."""
        if not value:
            raise serializers.ValidationError("Order must have at least one item.")
        return value

    def create(self, validated_data):
        """Create order with nested items."""
        items_data = validated_data.pop('items')
        order = Order.objects.create(**validated_data)
        
        for item_data in items_data:
            OrderItem.objects.create(order=order, **item_data)
        
        return order

    def update(self, instance, validated_data):
        """Update order and its items."""
        items_data = validated_data.pop('items', None)
        
        # Update order fields
        instance.customer = validated_data.get('customer', instance.customer)
        instance.save()

        # Update items if provided
        if items_data is not None:
            # Delete existing items
            instance.items.all().delete()
            
            # Create new items
            for item_data in items_data:
                OrderItem.objects.create(order=instance, **item_data)

        return instance


class OrderListSerializer(serializers.ModelSerializer):
    """Simplified serializer for order list view."""
    customer_name = serializers.CharField(source='customer.name', read_only=True)
    total_price = serializers.SerializerMethodField()
    items_count = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = ['id', 'customer', 'customer_name', 'order_date', 'items_count', 'total_price']
        read_only_fields = ['id', 'order_date']

    def get_total_price(self, obj):
        """Calculate total price of the order."""
        return obj.get_total_price()

    def get_items_count(self, obj):
        """Get count of items in the order."""
        return obj.items.count()