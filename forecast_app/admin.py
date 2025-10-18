from django.contrib import admin
from .models import SupplierData, SupplierAnalysis


@admin.register(SupplierData)
class SupplierDataAdmin(admin.ModelAdmin):
    list_display = ('order_id', 'supplier', 'item', 'delay_percentage', 'on_time_delivery', 'uploaded_at')
    list_filter = ('supplier', 'item', 'on_time_delivery', 'uploaded_at')
    search_fields = ('order_id', 'supplier', 'item')
    date_hierarchy = 'uploaded_at'


@admin.register(SupplierAnalysis)
class SupplierAnalysisAdmin(admin.ModelAdmin):
    list_display = ('item_name', 'best_supplier', 'delay_pct', 'analysis_date')
    list_filter = ('item_name', 'analysis_date')
    search_fields = ('item_name', 'best_supplier')
    date_hierarchy = 'analysis_date'
