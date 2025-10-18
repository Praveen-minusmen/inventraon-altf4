from django.db import models


class SupplierData(models.Model):
    """Model to store uploaded supplier data"""
    order_id = models.CharField(max_length=50)
    order_date = models.DateField()
    supplier = models.CharField(max_length=100)
    item = models.CharField(max_length=100)
    quantity = models.IntegerField()
    distance_km = models.FloatField()
    expected_delivery_days = models.IntegerField()
    delay_percentage = models.FloatField()
    delay_days = models.FloatField()
    on_time_delivery = models.BooleanField()
    month = models.IntegerField()
    quarter = models.IntegerField()
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-uploaded_at']

    def __str__(self):
        return f"{self.order_id} - {self.supplier} - {self.item}"


class SupplierAnalysis(models.Model):
    """Model to store analysis results"""
    item_name = models.CharField(max_length=100)
    best_supplier = models.CharField(max_length=100)
    delay_pct = models.FloatField()
    analysis_date = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['item_name']

    def __str__(self):
        return f"{self.item_name} - {self.best_supplier} ({self.delay_pct}%)"
