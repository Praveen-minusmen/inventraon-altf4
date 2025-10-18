from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='visualization_index'),
    path('history/', views.history_view, name='history'),
    path('schema/', views.schema_view, name='schema'),
    path('api/upload/', views.upload_dataset, name='upload_dataset'),
    path('api/query/', views.process_query, name='process_query'),
    path('api/history/<int:dataset_id>/', views.get_query_history, name='query_history'),
    path('api/schema/<int:dataset_id>/', views.get_dataset_schema, name='dataset_schema'),
]
