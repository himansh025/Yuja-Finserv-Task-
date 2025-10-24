from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal


class Customer(models.Model):
    """Customer model for storing customer information."""
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    joined_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-joined_on']
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['-joined_on']),
        ]

    def __str__(self):
        return f"{self.name} ({self.email})"


class Product(models.Model):
    """Product model for storing product information."""
    name = models.CharField(max_length=100)
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )

    class Meta:
        ordering = ['name']
        indexes = [
            models.Index(fields=['name']),
        ]

    def __str__(self):
        return f"{self.name} - ${self.price}"


class Order(models.Model):
    """Order model for storing customer orders."""
    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name='orders'
    )
    order_date = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-order_date']
        indexes = [
            models.Index(fields=['customer', '-order_date']),
            models.Index(fields=['-order_date']),
        ]

    def __str__(self):
        return f"Order #{self.id} - {self.customer.name}"

    def get_total_price(self):
        """Calculate total price of the order."""
        return sum(item.get_subtotal() for item in self.items.all())


class OrderItem(models.Model):
    """OrderItem model for storing items in an order."""
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items'
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='order_items'
    )
    quantity = models.IntegerField(
        default=1,
        validators=[MinValueValidator(1)]
    )

    class Meta:
        indexes = [
            models.Index(fields=['order', 'product']),
        ]

    def __str__(self):
        return f"{self.quantity}x {self.product.name} in Order #{self.order.id}"

    def get_subtotal(self):
        """Calculate subtotal for this order item."""
        return self.product.price * self.quantity