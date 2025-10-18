from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from datetime import timedelta
import json
import requests
from geopy.geocoders import Nominatim
from geopy.distance import geodesic

from .models import LogisticsTracking, LocationUpdate, DeliveryRoute
from supplier.models import Bid
from manufacturer.models import QuoteRequest

@login_required
def start_logistics(request, bid_id):
    """Start logistics tracking for a bid"""
    bid = get_object_or_404(Bid, id=bid_id)
    
    # Check if user is the supplier for this bid
    if bid.supplier.user != request.user:
        messages.error(request, "You don't have permission to start logistics for this bid")
        return redirect('supplier_dashboard')
    
    # Check if logistics already exists
    if hasattr(bid, 'logistics'):
        messages.info(request, "Logistics tracking already started for this order")
        return redirect('logistics_tracking', bid_id=bid_id)
    
    if request.method == 'POST':
        # Create logistics tracking
        logistics = LogisticsTracking.objects.create(
            bid=bid,
            status='in_transit',
            logistics_started_at=timezone.now(),
            delivery_person_name=request.POST.get('delivery_person_name', ''),
            delivery_person_phone=request.POST.get('delivery_person_phone', ''),
            vehicle_number=request.POST.get('vehicle_number', ''),
        )
        
        # Calculate estimated delivery time based on distance and transport mode
        estimated_time = calculate_delivery_time(bid)
        if estimated_time:
            logistics.estimated_delivery_time = estimated_time
            logistics.save()
        
        messages.success(request, 'Logistics tracking started successfully!')
        return redirect('logistics_tracking', bid_id=bid_id)
    
    return render(request, 'logistics/start_logistics.html', {'bid': bid})

@login_required
def logistics_tracking(request, bid_id):
    """View logistics tracking details"""
    bid = get_object_or_404(Bid, id=bid_id)
    
    # Check if user has permission (supplier or manufacturer)
    if request.user not in [bid.supplier.user, bid.quote.manufacturer.user]:
        messages.error(request, "You don't have permission to view this logistics tracking")
        return redirect('home')
    
    try:
        logistics = bid.logistics
    except LogisticsTracking.DoesNotExist:
        messages.error(request, "Logistics tracking not found for this order")
        return redirect('home')
    
    # Get recent location updates
    recent_locations = logistics.location_updates.all()[:10]
    
    context = {
        'bid': bid,
        'logistics': logistics,
        'recent_locations': recent_locations,
        'is_supplier': request.user == bid.supplier.user,
        'is_manufacturer': request.user == bid.quote.manufacturer.user,
    }
    
    return render(request, 'logistics/tracking.html', context)

@login_required
@csrf_exempt
def update_location(request, bid_id):
    """Update current location for logistics tracking"""
    if request.method != 'POST':
        return JsonResponse({'error': 'POST method required'}, status=400)
    
    try:
        bid = get_object_or_404(Bid, id=bid_id)
        logistics = bid.logistics
        
        # Check if user is the supplier
        if bid.supplier.user != request.user:
            return JsonResponse({'error': 'Permission denied'}, status=403)
        
        data = json.loads(request.body)
        latitude = float(data.get('latitude'))
        longitude = float(data.get('longitude'))
        speed = data.get('speed')
        accuracy = data.get('accuracy')
        
        # Update current location
        logistics.current_latitude = latitude
        logistics.current_longitude = longitude
        logistics.last_location_update = timezone.now()
        
        # Get address from coordinates
        try:
            geolocator = Nominatim(user_agent="supplychain_app")
            location = geolocator.reverse(f"{latitude}, {longitude}")
            logistics.current_address = location.address if location else ""
        except:
            logistics.current_address = f"Lat: {latitude}, Lng: {longitude}"
        
        logistics.save()
        
        # Create location update record
        LocationUpdate.objects.create(
            logistics=logistics,
            latitude=latitude,
            longitude=longitude,
            address=logistics.current_address,
            speed=speed,
            accuracy=accuracy
        )
        
        return JsonResponse({
            'success': True,
            'message': 'Location updated successfully',
            'address': logistics.current_address
        })
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

@login_required
def update_status(request, bid_id):
    """Update logistics status"""
    bid = get_object_or_404(Bid, id=bid_id)
    
    # Check if user is the supplier
    if bid.supplier.user != request.user:
        messages.error(request, "You don't have permission to update logistics status")
        return redirect('logistics_tracking', bid_id=bid_id)
    
    try:
        logistics = bid.logistics
    except LogisticsTracking.DoesNotExist:
        messages.error(request, "Logistics tracking not found")
        return redirect('supplier_dashboard')
    
    if request.method == 'POST':
        new_status = request.POST.get('status')
        delivery_notes = request.POST.get('delivery_notes', '')
        
        if new_status in dict(LogisticsTracking.STATUS_CHOICES):
            logistics.status = new_status
            logistics.delivery_notes = delivery_notes
            
            if new_status == 'delivered':
                logistics.actual_delivery_time = timezone.now()
            
            logistics.save()
            messages.success(request, f'Status updated to {logistics.get_status_display()}')
        
        return redirect('logistics_tracking', bid_id=bid_id)
    
    return render(request, 'logistics/update_status.html', {
        'bid': bid,
        'logistics': logistics,
        'status_choices': LogisticsTracking.STATUS_CHOICES
    })

@login_required
def mark_delivered(request, bid_id):
    """Mark order as delivered (for manufacturers)"""
    bid = get_object_or_404(Bid, id=bid_id)
    
    # Check if user is the manufacturer
    if bid.quote.manufacturer.user != request.user:
        messages.error(request, "You don't have permission to mark this order as delivered")
        return redirect('manufacturer_dashboard')
    
    try:
        logistics = bid.logistics
    except LogisticsTracking.DoesNotExist:
        messages.error(request, "Logistics tracking not found for this order")
        return redirect('manufacturer_dashboard')
    
    if request.method == 'POST':
        delivery_notes = request.POST.get('delivery_notes', '')
        
        logistics.status = 'delivered'
        logistics.actual_delivery_time = timezone.now()
        logistics.delivery_notes = delivery_notes
        logistics.save()
        
        messages.success(request, 'Order marked as delivered successfully!')
        return redirect('logistics_tracking', bid_id=bid_id)
    
    return render(request, 'logistics/mark_delivered.html', {
        'bid': bid,
        'logistics': logistics
    })

@login_required
def get_live_location(request, bid_id):
    """Get live location data for tracking"""
    bid = get_object_or_404(Bid, id=bid_id)
    
    # Check if user has permission
    if request.user not in [bid.supplier.user, bid.quote.manufacturer.user]:
        return JsonResponse({'error': 'Permission denied'}, status=403)
    
    try:
        logistics = bid.logistics
    except LogisticsTracking.DoesNotExist:
        return JsonResponse({'error': 'Logistics tracking not found'}, status=404)
    
    # Get recent location updates
    recent_updates = logistics.location_updates.all()[:5]
    
    data = {
        'status': logistics.status,
        'current_location': {
            'latitude': float(logistics.current_latitude) if logistics.current_latitude else None,
            'longitude': float(logistics.current_longitude) if logistics.current_longitude else None,
            'address': logistics.current_address,
            'last_update': logistics.last_location_update.isoformat() if logistics.last_location_update else None,
        },
        'delivery_info': {
            'estimated_delivery': logistics.estimated_delivery_time.isoformat() if logistics.estimated_delivery_time else None,
            'actual_delivery': logistics.actual_delivery_time.isoformat() if logistics.actual_delivery_time else None,
            'delivery_person': logistics.delivery_person_name,
            'vehicle_number': logistics.vehicle_number,
        },
        'recent_updates': [
            {
                'latitude': float(update.latitude),
                'longitude': float(update.longitude),
                'address': update.address,
                'timestamp': update.timestamp.isoformat(),
                'speed': float(update.speed) if update.speed else None,
            }
            for update in recent_updates
        ],
        'progress_percentage': logistics.get_delivery_progress_percentage(),
        'is_delayed': logistics.is_delayed(),
    }
    
    return JsonResponse(data)

def calculate_delivery_time(bid):
    """Calculate estimated delivery time based on distance and transport mode"""
    try:
        # Get supplier and manufacturer locations
        supplier_city = f"{bid.supplier.city}, {bid.supplier.state}"
        manufacturer_city = f"{bid.quote.manufacturer.city}, {bid.quote.manufacturer.state}"
        
        # Use geocoding to get coordinates
        geolocator = Nominatim(user_agent="supplychain_app")
        
        supplier_location = geolocator.geocode(supplier_city)
        manufacturer_location = geolocator.geocode(manufacturer_city)
        
        if supplier_location and manufacturer_location:
            # Calculate distance
            distance = geodesic(
                (supplier_location.latitude, supplier_location.longitude),
                (manufacturer_location.latitude, manufacturer_location.longitude)
            ).kilometers
            
            # Calculate delivery time based on transport mode
            if bid.transport_mode == 'road':
                # Average speed: 60 km/h for road transport
                hours = distance / 60
            else:  # air transport
                # Average speed: 500 km/h for air transport
                hours = distance / 500
            
            # Add buffer time
            hours += 2  # 2 hours buffer
            
            estimated_time = timezone.now() + timedelta(hours=hours)
            return estimated_time
            
    except Exception as e:
        print(f"Error calculating delivery time: {e}")
    
    return None
