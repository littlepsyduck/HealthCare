from django.db import models
from decimal import Decimal
import uuid

class PatientModel(models.Model):
    id = models.CharField(max_length=36, primary_key=True, default=uuid.uuid4)
    user_id = models.CharField(max_length=36, unique=True, db_index=True)
    fullname = models.CharField(max_length=200)
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=20, blank=True)
    total_spent = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    
    # Insurance Info
    insurance_card_number = models.CharField(max_length=50, blank=True)
    insurance_provider = models.CharField(max_length=100, blank=True)
    insurance_expire_date = models.DateField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'patients'

    def __str__(self):
        return f"{self.fullname} ({self.user_id})"

class PatientInfoModel(models.Model):
    id = models.CharField(max_length=36, primary_key=True, default=uuid.uuid4)
    patient = models.ForeignKey(PatientModel, on_delete=models.CASCADE, related_name='info_list')
    info_type = models.CharField(max_length=50) # 'address', 'emergency_contact'
    value = models.TextField()
    is_primary = models.BooleanField(default=False)

    class Meta:
        db_table = 'patient_info'

    def __str__(self):
        return f"{self.info_type}: {self.value[:20]}"
