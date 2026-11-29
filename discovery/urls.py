from django.urls import path

from . import views

app_name = 'discovery'

urlpatterns = [
    path('', views.discovery_view, name='index'),
    path('vendor-locations/', views.vendor_locations_view, name='vendor-locations'),
]
