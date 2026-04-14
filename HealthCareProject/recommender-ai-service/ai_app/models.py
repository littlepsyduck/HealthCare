from django.db import models
import uuid

class UserItemInteraction(models.Model):
    id = models.CharField(max_length=36, primary_key=True, default=uuid.uuid4)
    user_id = models.CharField(max_length=36, db_index=True)
    product_id = models.CharField(max_length=36, db_index=True)
    interaction_type = models.CharField(max_length=30)
    weight = models.DecimalField(max_digits=3, decimal_places=1)
    context = models.JSONField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "user_item_interactions"
