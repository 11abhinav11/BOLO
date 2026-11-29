(function () {
    "use strict";

    function distanceInKilometers(startLatitude, startLongitude, endLatitude, endLongitude) {
        const earthRadiusKm = 6371;
        const toRadians = function (degrees) {
            return degrees * Math.PI / 180;
        };
        const latitudeDifference = toRadians(endLatitude - startLatitude);
        const longitudeDifference = toRadians(endLongitude - startLongitude);
        const haversine = Math.sin(latitudeDifference / 2) ** 2
            + Math.cos(toRadians(startLatitude))
            * Math.cos(toRadians(endLatitude))
            * Math.sin(longitudeDifference / 2) ** 2;

        return 2 * earthRadiusKm * Math.asin(Math.sqrt(haversine));
    }

    function initializeLocationMap(element) {
        const status = element.querySelector("[data-map-status]");
        const action = element.querySelector("[data-map-action]");
        const canvas = element.querySelector("[data-map-canvas]");
        const markerUrl = element.dataset.markerUrl;
        const radiusKm = Number(element.dataset.radiusKm);
        let map;
        let markers;
        let lastPosition;

        function setStatus(message) {
            status.textContent = message;
        }

        function resetAction() {
            action.disabled = false;
            action.textContent = lastPosition ? "Refresh nearby pins" : "Use my location";
        }

        function getMap() {
            if (!window.L) {
                throw new Error("The map library could not be loaded. Check your connection and try again.");
            }

            canvas.hidden = false;
            if (!map) {
                map = window.L.map(canvas);
                window.L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
                    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
                    maxZoom: 19
                }).addTo(map);
                markers = window.L.layerGroup().addTo(map);
            }

            map.invalidateSize();
            return map;
        }

        async function showNearbyPins(position) {
            const latitude = position.coords.latitude;
            const longitude = position.coords.longitude;
            lastPosition = [latitude, longitude];

            try {
                const activeMap = getMap();
                activeMap.setView(lastPosition, 13);
                markers.clearLayers();
                setStatus("Looking for vendor pins within " + radiusKm + " km…");

                const response = await fetch(markerUrl, {
                    headers: { "Accept": "application/json" }
                });
                if (!response.ok) {
                    throw new Error("Vendor locations could not be loaded. Please try again.");
                }

                const data = await response.json();
                if (!Array.isArray(data.locations)) {
                    throw new Error("Vendor locations could not be loaded. Please try again.");
                }

                const nearby = data.locations.filter(function (location) {
                    return Number.isFinite(location.latitude)
                        && Number.isFinite(location.longitude)
                        && distanceInKilometers(
                            latitude,
                            longitude,
                            location.latitude,
                            location.longitude
                        ) <= radiusKm;
                });

                nearby.forEach(function (location) {
                    window.L.marker([location.latitude, location.longitude]).addTo(markers);
                });

                if (nearby.length) {
                    const bounds = window.L.latLngBounds(
                        [lastPosition].concat(nearby.map(function (location) {
                            return [location.latitude, location.longitude];
                        }))
                    );
                    activeMap.fitBounds(bounds, { padding: [32, 32], maxZoom: 14 });
                    setStatus(
                        nearby.length + (nearby.length === 1 ? " vendor pin" : " vendor pins")
                        + " found within " + radiusKm + " km."
                    );
                } else {
                    setStatus("No vendor pins found within " + radiusKm + " km.");
                }
            } catch (error) {
                setStatus(error.message);
            } finally {
                resetAction();
            }
        }

        if (!navigator.geolocation) {
            action.disabled = true;
            setStatus("Location sharing is not available in this browser.");
            return;
        }

        action.addEventListener("click", function () {
            action.disabled = true;
            action.textContent = "Getting your location…";
            setStatus("Waiting for location permission…");
            navigator.geolocation.getCurrentPosition(
                showNearbyPins,
                function (error) {
                    const message = error.code === error.PERMISSION_DENIED
                        ? "Location permission was denied. Enable location access in your browser to see nearby pins."
                        : "Your location could not be determined. Check your device settings and try again.";
                    setStatus(message);
                    resetAction();
                },
                { enableHighAccuracy: false, timeout: 10000, maximumAge: 60000 }
            );
        });
    }

    document.addEventListener("DOMContentLoaded", function () {
        document.querySelectorAll("[data-location-map]").forEach(initializeLocationMap);
    });
})();
