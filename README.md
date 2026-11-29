# BOLO

## Vendor discovery

The public discovery page is available at `/discover/`. Visitors can allow
their browser to use their location to see map pins for vendors within 5 km.
Vendor coordinates come from `accounts.VendorProfile`; vendors without valid
coordinates are not shown.

The reusable `maps` Django app owns the Leaflet map component and its static
assets. It uses OpenStreetMap tiles and displays the required map attribution.

## Vendor product search API

Products are stored in the `vendors.Product` model and linked to
`accounts.VendorProfile`. Prices are text values that include their unit, such
as `₹120/kg` or `₹25 each`.

Search active vendors with a case-insensitive partial product-name match:

```text
GET /api/vendors/?product=milk
```

The JSON response groups matching products under each vendor and includes
their coordinates:

```json
{
  "vendors": [
    {
      "id": 1,
      "business_name": "Green Market",
      "latitude": 12.5,
      "longitude": 77.6,
      "products": [
        {
          "product_name": "Organic Milk",
          "price": "₹60/litre"
        }
      ]
    }
  ]
}
```

Apply the product table migration with `python manage.py migrate`.