from django.urls import path

from .views import vendor_search_view

app_name = 'vendors'

urlpatterns = [
    path('vendors/', vendor_search_view, name='search'),
]
