from django.db import models
import uuid

class DiseaseModel(models.Model):
    id = models.CharField(max_length=36, primary_key=True, default=uuid.uuid4)
    icd10_code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=255)
    description = models.TextField()
    
    class Meta:
        db_table = "diseases"

class SymptomModel(models.Model):
    id = models.CharField(max_length=36, primary_key=True, default=uuid.uuid4)
    name = models.CharField(max_length=255, unique=True)
    description = models.TextField(null=True, blank=True)
    
    class Meta:
        db_table = "symptoms"

class DiseaseSymptomModel(models.Model):
    disease = models.ForeignKey(DiseaseModel, on_delete=models.CASCADE)
    symptom = models.ForeignKey(SymptomModel, on_delete=models.CASCADE)
    confidence = models.FloatField(default=1.0)
    
    class Meta:
        db_table = "disease_symptoms"
        unique_together = ('disease', 'symptom')
