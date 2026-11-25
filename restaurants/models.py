from django.db import models
from django.conf import settings

# Restaurant Model
class Restaurant(models.Model):

    name = models.CharField(max_length=200)

    location = models.CharField(max_length=200)

    cuisine = models.CharField(max_length=200)

    rating = models.FloatField(default=0)

    delivery_time = models.CharField(max_length=50)

    price_for_one = models.IntegerField()

    image = models.URLField(blank=True)

    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


# Category Model
class Category(models.Model):

    name = models.CharField(max_length=100)

    image = models.URLField(blank=True)

    def __str__(self):
        return self.name


# Food Item Model
class FoodItem(models.Model):

    restaurant = models.ForeignKey(
        Restaurant,
        on_delete=models.CASCADE,
        related_name='food_items'
    )

    name = models.CharField(max_length=200)

    description = models.TextField(blank=True)

    price = models.IntegerField()

    image = models.URLField(blank=True)

    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    def __str__(self):
        return self.name
  # Customer Order
class Order(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='orders'
    )

    customer_name = models.CharField(max_length=200)
    phone = models.CharField(max_length=15)
    address = models.TextField()

    subtotal = models.IntegerField()
    delivery_fee = models.IntegerField(default=30)
    total_amount = models.IntegerField()

    payment_method = models.CharField(
        max_length=50,
        default='Cash on Delivery'
    )

    payment_status = models.CharField(
        max_length=50,
        default='Pending'
    )

    order_status = models.CharField(
        max_length=50,
        default='Confirmed'
    )

    delivery_method = models.CharField(
        max_length=50,
        default='Home Delivery'
    )

    estimated_delivery = models.CharField(
        max_length=50,
        default='30-45 minutes'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order #{self.id} - {self.customer_name}"


# Items belonging to an order
class OrderItem(models.Model):

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items'
    )

    food_name = models.CharField(max_length=200)
    price = models.IntegerField()
    quantity = models.IntegerField()
    subtotal = models.IntegerField()

    def __str__(self):
        return self.food_name
