from django.db import models
from django.contrib.auth.models import User
from supplier.models import Bid
from manufacturer.models import QuoteRequest
import json

class LogisticsTracking(models.Model):
    """Model to track logistics and delivery status"""
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_transit', 'In Transit'),
        ('out_for_delivery', 'Out for Delivery'),
        ('delivered', 'Delivered'),
        ('delayed', 'Delayed'),
        ('cancelled', 'Cancelled'),
    ]
    
    bid = models.OneToOneField(Bid, on_delete=models.CASCADE, related_name='logistics')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Location tracking
    current_latitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    current_longitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    current_address = models.TextField(blank=True, null=True)
    
    # Delivery information
    estimated_delivery_time = models.DateTimeField(null=True, blank=True)
    actual_delivery_time = models.DateTimeField(null=True, blank=True)
    delivery_notes = models.TextField(blank=True)
    
    # Timestamps
    logistics_started_at = models.DateTimeField(null=True, blank=True)
    last_location_update = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Delivery person information
    delivery_person_name = models.CharField(max_length=100, blank=True)
    delivery_person_phone = models.CharField(max_length=20, blank=True)
    vehicle_number = models.CharField(max_length=20, blank=True)
    
    class Meta:
        verbose_name = "Logistics Tracking"
        verbose_name_plural = "Logistics Tracking"
    
    def __str__(self):
        return f"Logistics for {self.bid.quote.product} - {self.get_status_display()}"
    
    def get_delivery_progress_percentage(self):
        """Calculate delivery progress percentage based on status"""
        progress_map = {
            'pending': 0,
            'in_transit': 25,
            'out_for_delivery': 75,
            'delivered': 100,
            'delayed': 50,
            'cancelled': 0,
        }
        return progress_map.get(self.status, 0)
    
    def is_delayed(self):
        """Check if delivery is delayed"""
        if self.estimated_delivery_time and self.status != 'delivered':
            from django.utils import timezone
            return timezone.now() > self.estimated_delivery_time
        return False

class LocationUpdate(models.Model):
    """Model to store location history for tracking"""
    
    logistics = models.ForeignKey(LogisticsTracking, on_delete=models.CASCADE, related_name='location_updates')
    latitude = models.DecimalField(max_digits=10, decimal_places=7)
    longitude = models.DecimalField(max_digits=10, decimal_places=7)
    address = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    speed = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, help_text="Speed in km/h")
    accuracy = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, help_text="Location accuracy in meters")
    
    class Meta:
        ordering = ['-timestamp']
        verbose_name = "Location Update"
        verbose_name_plural = "Location Updates"
    
    def __str__(self):
        return f"Location Update at {self.timestamp.strftime('%Y-%m-%d %H:%M')}"

class DeliveryRoute(models.Model):
    """Model to store planned delivery routes"""
    
    logistics = models.ForeignKey(LogisticsTracking, on_delete=models.CASCADE, related_name='routes')
    route_data = models.JSONField(help_text="Stores route coordinates and waypoints")
    total_distance = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, help_text="Total distance in km")
    estimated_duration = models.DurationField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Delivery Route"
        verbose_name_plural = "Delivery Routes"
    
    def __str__(self):
        return f"Route for {self.logistics.bid.quote.product}"
    
    def get_route_coordinates(self):
        """Extract coordinates from route data"""
        if self.route_data and 'coordinates' in self.route_data:
            return self.route_data['coordinates']
        return []
