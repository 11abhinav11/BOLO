from django.db import models

from accounts.models import VendorProfile


class Product(models.Model):
    vendor = models.ForeignKey(
        VendorProfile,
        on_delete=models.CASCADE,
        related_name='products',
    )
    product_name = models.CharField(max_length=150)
    price = models.CharField(max_length=100)

    def __str__(self):
        return f'{self.product_name} ({self.price})'
