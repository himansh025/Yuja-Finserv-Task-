from django.contrib import admin
from .models import Customer, Product, Order, OrderItem


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    """Admin interface for Customer model."""
    list_display = ['id', 'name', 'email', 'joined_on']
    search_fields = ['name', 'email']
    list_filter = ['joined_on']
    readonly_fields = ['joined_on']


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """Admin interface for Product model."""
    list_display = ['id', 'name', 'price']
    search_fields = ['name']
    list_filter = ['price']


class OrderItemInline(admin.TabularInline):
    """Inline admin for OrderItem."""
    model = OrderItem
    extra = 1
    fields = ['product', 'quantity']


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """Admin interface for Order model."""
    list_display = ['id', 'customer', 'order_date', 'get_total_price']
    search_fields = ['customer__name', 'customer__email']
    list_filter = ['order_date']
    readonly_fields = ['order_date']
    inlines = [OrderItemInline]
    
    def get_total_price(self, obj):
        """Display total price in admin list."""
        return f"${obj.get_total_price():.2f}"
    get_total_price.short_description = 'Total Price'


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    """Admin interface for OrderItem model."""
    list_display = ['id', 'order', 'product', 'quantity', 'get_subtotal']
    search_fields = ['order__id', 'product__name']
    list_filter = ['product']
    
    def get_subtotal(self, obj):
        """Display subtotal in admin list."""
        return f"${obj.get_subtotal():.2f}"
    get_subtotal.short_description = 'Subtotal'