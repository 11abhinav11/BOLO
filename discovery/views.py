import math

from django.http import JsonResponse
from django.shortcuts import render

from accounts.models import User, VendorProfile


def discovery_view(request):
    return render(request, 'discovery/index.html')


def vendor_locations_view(request):
    vendor_locations = VendorProfile.objects.filter(
        user__role=User.Role.VENDOR,
        user__is_active=True,
        latitude__isnull=False,
        longitude__isnull=False,
    ).values_list('latitude', 'longitude')

    locations = [
        {'latitude': latitude, 'longitude': longitude}
        for latitude, longitude in vendor_locations
        if math.isfinite(latitude)
        and math.isfinite(longitude)
        and -90 <= latitude <= 90
        and -180 <= longitude <= 180
    ]
    return JsonResponse({'locations': locations})
