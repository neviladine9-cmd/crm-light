from django.db import models

#from django.db import models

class Product(models.Model):
    SERVICE_TYPES = [
        ("MOBILE", "Mobile"),
        ("FIXED", "Fixed"),
        ("INTERNET", "Internet"),
    ]
    name = models.CharField(max_length=120)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    service_type = models.CharField(max_length=16, choices=SERVICE_TYPES, default="INTERNET")

    def __str__(self):
        return self.name

