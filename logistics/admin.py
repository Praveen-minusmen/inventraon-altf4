from django.contrib import admin
from .models import LogisticsTracking, LocationUpdate, DeliveryRoute

@admin.register(LogisticsTracking)
class LogisticsTrackingAdmin(admin.ModelAdmin):
    list_display = ['bid', 'status', 'delivery_person_name', 'estimated_delivery_time', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['bid__quote__product', 'delivery_person_name', 'vehicle_number']
    readonly_fields = ['created_at', 'updated_at', 'last_location_update']

@admin.register(LocationUpdate)
class LocationUpdateAdmin(admin.ModelAdmin):
    list_display = ['logistics', 'latitude', 'longitude', 'timestamp', 'speed']
    list_filter = ['timestamp']
    search_fields = ['logistics__bid__quote__product']

@admin.register(DeliveryRoute)
class DeliveryRouteAdmin(admin.ModelAdmin):
    list_display = ['logistics', 'total_distance', 'estimated_duration', 'created_at']
    search_fields = ['logistics__bid__quote__product']
