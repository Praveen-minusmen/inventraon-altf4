from django.urls import path
from . import views

app_name = 'logistics'

urlpatterns = [
    path('start/<int:bid_id>/', views.start_logistics, name='start_logistics'),
    path('tracking/<int:bid_id>/', views.logistics_tracking, name='logistics_tracking'),
    path('update-location/<int:bid_id>/', views.update_location, name='update_location'),
    path('update-status/<int:bid_id>/', views.update_status, name='update_status'),
    path('mark-delivered/<int:bid_id>/', views.mark_delivered, name='mark_delivered'),
    path('live-location/<int:bid_id>/', views.get_live_location, name='get_live_location'),
]
