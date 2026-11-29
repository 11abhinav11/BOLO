from django.http import JsonResponse
from django.views.decorators.http import require_GET

from accounts.models import User

from .models import Product


@require_GET
def vendor_search_view(request):
    search_term = request.GET.get('product', '').strip()
    if not search_term:
        return JsonResponse(
            {'error': 'The product query parameter is required.'},
            status=400,
        )

    products = Product.objects.filter(
        product_name__icontains=search_term,
        vendor__user__role=User.Role.VENDOR,
        vendor__user__is_active=True,
    ).select_related('vendor').order_by(
        'vendor__business_name',
        'product_name',
        'pk',
    )

    vendors_by_id = {}
    for product in products:
        vendor = product.vendor
        vendor_result = vendors_by_id.setdefault(
            vendor.pk,
            {
                'id': vendor.pk,
                'business_name': vendor.business_name,
                'latitude': vendor.latitude,
                'longitude': vendor.longitude,
                'products': [],
            },
        )
        vendor_result['products'].append(
            {
                'product_name': product.product_name,
                'price': product.price,
            }
        )

    return JsonResponse({'vendors': list(vendors_by_id.values())})
