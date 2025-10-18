from django.db import models
import json


class Dataset(models.Model):
    name = models.CharField(max_length=255)
    file = models.FileField(upload_to='datasets/')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    data_preview = models.JSONField(default=list, blank=True)
    columns = models.JSONField(default=list, blank=True)
    
    def __str__(self):
        return self.name


class QueryHistory(models.Model):
    dataset = models.ForeignKey(Dataset, on_delete=models.CASCADE, related_name='queries')
    query_text = models.TextField()
    generated_sql = models.TextField()
    results = models.JSONField(default=list, blank=True)
    execution_time = models.FloatField()
    chart_data = models.JSONField(default=list, blank=True)
    chart_type = models.CharField(max_length=50, default='bar')
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Query: {self.query_text[:50]}..."
