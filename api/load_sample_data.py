"""
Script to load sample data into the database.
Run with: python manage.py shell < load_sample_data.py
"""

from api.models import Customer, Product, Order, OrderItem
from decimal import Decimal

print("Loading sample data...")

# Create Customers
customers = [
    Customer.objects.create(name="John Doe", email="john@example.com"),
    Customer.objects.create(name="Jane Smith", email="jane@example.com"),
    Customer.objects.create(name="Bob Johnson", email="bob@example.com"),
    Customer.objects.create(name="Alice Williams", email="alice@example.com"),
    Customer.objects.create(name="Charlie Brown", email="charlie@example.com"),
]
print(f"Created {len(customers)} customers")

# Create Products
products = [
    Product.objects.create(name="Laptop", price=Decimal("999.99")),
    Product.objects.create(name="Mouse", price=Decimal("29.99")),
    Product.objects.create(name="Keyboard", price=Decimal("79.99")),
    Product.objects.create(name="Monitor", price=Decimal("299.99")),
    Product.objects.create(name="USB Cable", price=Decimal("9.99")),
    Product.objects.create(name="Webcam", price=Decimal("89.99")),
    Product.objects.create(name="Headphones", price=Decimal("149.99")),
    Product.objects.create(name="Desk Lamp", price=Decimal("39.99")),
]
print(f"Created {len(products)} products")

# Create Orders with Items
orders_data = [
    # John's orders
    {
        'customer': customers[0],
        'items': [
            {'product': products[0], 'quantity': 1},  # Laptop
            {'product': products[1], 'quantity': 2},  # Mouse x2
        ]
    },
    {
        'customer': customers[0],
        'items': [
            {'product': products[3], 'quantity': 2},  # Monitor x2
            {'product': products[2], 'quantity': 1},  # Keyboard
        ]
    },
    # Jane's orders
    {
        'customer': customers[1],
        'items': [
            {'product': products[0], 'quantity': 2},  # Laptop x2
            {'product': products[1], 'quantity': 2},  # Mouse x2
            {'product': products[2], 'quantity': 2},  # Keyboard x2
        ]
    },
    {
        'customer': customers[1],
        'items': [
            {'product': products[6], 'quantity': 3},  # Headphones x3
        ]
    },
    # Bob's orders
    {
        'customer': customers[2],
        'items': [
            {'product': products[4], 'quantity': 5},  # USB Cable x5
            {'product': products[5], 'quantity': 1},  # Webcam
        ]
    },
    # Alice's orders
    {
        'customer': customers[3],
        'items': [
            {'product': products[3], 'quantity': 1},  # Monitor
            {'product': products[7], 'quantity': 2},  # Desk Lamp x2
        ]
    },
    {
        'customer': customers[3],
        'items': [
            {'product': products[1], 'quantity': 3},  # Mouse x3
            {'product': products[4], 'quantity': 10},  # USB Cable x10
        ]
    },
    # Charlie's orders
    {
        'customer': customers[4],
        'items': [
            {'product': products[0], 'quantity': 1},  # Laptop
            {'product': products[2], 'quantity': 1},  # Keyboard
            {'product': products[1], 'quantity': 1},  # Mouse
            {'product': products[3], 'quantity': 1},  # Monitor
        ]
    },
]

order_count = 0
for order_data in orders_data:
    order = Order.objects.create(customer=order_data['customer'])
    for item_data in order_data['items']:
        OrderItem.objects.create(
            order=order,
            product=item_data['product'],
            quantity=item_data['quantity']
        )
    order_count += 1

print(f"Created {order_count} orders with items")
print("\nSample data loaded successfully!")
print("\nYou can now:")
print("1. Access the API at http://localhost:8000/api/")
print("2. Use the admin interface at http://localhost:8000/admin/")
print("3. Test the analytics endpoints")