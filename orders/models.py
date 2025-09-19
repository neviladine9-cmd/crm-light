# Create your models here.
from django.db import models
from django.conf import settings
from customers.models import Customer
###from products.models import Product   # ← komentoje këtë rresht nëse ende s'ke Product

class Order(models.Model):
    STATUS_CHOICES = [
        ("DRAFT", "Draft"),
        ("IN_PROGRESS", "In Progress"),
        ("CLOSED", "Closed"),
        ("CANCELLED", "Cancelled"),
    ]

    order_number = models.CharField(max_length=20, unique=True, blank=True)
    customer     = models.ForeignKey(Customer, on_delete=models.PROTECT)
    status       = models.CharField(max_length=16, choices=STATUS_CHOICES, default="DRAFT")
    created_time = models.DateTimeField(auto_now_add=True)
    created_by   = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    service_type = models.CharField(max_length=16, blank=True)

    def save(self, *args, **kwargs):
        if not self.order_number:
            from django.utils.crypto import get_random_string
            self.order_number = "ORD-" + get_random_string(8).upper()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.order_number


class OrderDetail(models.Model):
    order    = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="details")
    product  = models.ForeignKey('products.Product', on_delete=models.PROTECT)  # ← komentoje nëse s’ke Product
    quantity = models.PositiveIntegerField(default=1)
    price    = models.DecimalField(max_digits=10, decimal_places=2)

    @property
    def line_total(self):
        return self.quantity * self.price
