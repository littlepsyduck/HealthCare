from django.db import models
from decimal import Decimal
import uuid

class CategoryModel(models.Model):
    id = models.CharField(max_length=36, primary_key=True, default=uuid.uuid4)
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True, null=True)

    class Meta:
        db_table = 'categories'

    def __str__(self):
        return self.name


class ProductModel(models.Model):
    id = models.CharField(max_length=36, primary_key=True, default=uuid.uuid4)
    name = models.CharField(max_length=200)
    sku = models.CharField(max_length=50, unique=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.ForeignKey(CategoryModel, on_delete=models.SET_NULL, null=True, related_name='products')
    is_prescription_required = models.BooleanField(default=False)
    total_quantity = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'products'

    def __str__(self):
        return self.name


class BatchModel(models.Model):
    id = models.CharField(max_length=36, primary_key=True, default=uuid.uuid4)
    product = models.ForeignKey(ProductModel, on_delete=models.CASCADE, related_name='batches')
    batch_number = models.CharField(max_length=50)
    expiration_date = models.DateField(null=True, blank=True)
    initial_quantity = models.IntegerField()
    current_quantity = models.IntegerField()
    received_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'batches'

    def __str__(self):
        return f"{self.product.name} - {self.batch_number}"
