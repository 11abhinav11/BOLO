# BOLO

## Vendor discovery

The public discovery page is available at `/discover/`. Visitors can allow
their browser to use their location to see map pins for vendors within 5 km.
Vendor coordinates come from `accounts.VendorProfile`; vendors without valid
coordinates are not shown.

The reusable `maps` Django app owns the Leaflet map component and its static
assets. It uses OpenStreetMap tiles and displays the required map attribution.