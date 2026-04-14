from django.db import models
import uuid

class OrderModel(models.Model):
    id = models.CharField(max_length=36, primary_key=True, default=uuid.uuid4)
    user_id = models.CharField(max_length=36, db_index=True)
    status = models.CharField(max_length=30, default="PENDING")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'orders'

    def __str__(self):
        return f"Order {self.id} - {self.status}"


class OrderItemModel(models.Model):
    id = models.CharField(max_length=36, primary_key=True, default=uuid.uuid4)
    order = models.ForeignKey(OrderModel, related_name="items", on_delete=models.CASCADE)
    product_id = models.CharField(max_length=36)
    name = models.CharField(max_length=200)
    quantity = models.IntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        db_table = 'order_items'

    def __str__(self):
        return f"{self.name} x {self.quantity}"
