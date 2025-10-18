from django.contrib import admin
from .models import Dataset, QueryHistory


@admin.register(Dataset)
class DatasetAdmin(admin.ModelAdmin):
    list_display = ['name', 'uploaded_at']
    list_filter = ['uploaded_at']
    search_fields = ['name']


@admin.register(QueryHistory)
class QueryHistoryAdmin(admin.ModelAdmin):
    list_display = ['dataset', 'query_text', 'execution_time', 'created_at']
    list_filter = ['created_at', 'chart_type']
    search_fields = ['query_text', 'generated_sql']
