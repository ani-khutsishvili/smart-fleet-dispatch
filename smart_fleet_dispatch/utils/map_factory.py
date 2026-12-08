from __future__ import annotations

import json

import folium

from smart_fleet_dispatch.models import Driver, RideRequest


class FleetMapFactory:
    _MAX_ANIMATED_DRIVERS = 12

    @staticmethod
    def create_html(drivers: list[Driver], requests: list[RideRequest]) -> str:
        fleet_map = folium.Map(location=[41.7151, 44.8271], zoom_start=12, control_scale=True)
        visible_requests = requests[:100]

        for request in requests[:100]:
            folium.Marker(
                location=[request.pickup_x, request.pickup_y],
                tooltip=f"Pickup request #{request.id}",
                icon=folium.Icon(color="blue", icon="user", prefix="fa"),
            ).add_to(fleet_map)
            folium.Marker(
                location=[request.destination_x, request.destination_y],
                tooltip=f"Destination request #{request.id}",
                icon=folium.Icon(color="red", icon="flag", prefix="fa"),
            ).add_to(fleet_map)

        for driver in drivers[:100]:
            folium.CircleMarker(
                location=[driver.current_x, driver.current_y],
                radius=5,
                tooltip=f"Driver: {driver.name} ({driver.status})",
                color=FleetMapFactory._driver_color(driver.status),
                fill=True,
                fill_color=FleetMapFactory._driver_color(driver.status),
                fill_opacity=0.8,
            ).add_to(fleet_map)

        moving_drivers = FleetMapFactory._moving_driver_payload(drivers, visible_requests)
        if not moving_drivers:
            return fleet_map.get_root().render()

        html = fleet_map.get_root().render()
        if moving_drivers:
            animation = FleetMapFactory._animation_styles() + FleetMapFactory._animation_script(
                fleet_map.get_name(),
                moving_drivers,
            )
            return html.replace("</body>", f"{animation}</body>")
        return html

    @staticmethod
    def _driver_color(status: str) -> str:
        return {
            "available": "#16a34a",
            "busy": "#f97316",
            "offline": "#6b7280",
        }.get(status, "#2563eb")

    @staticmethod
    def _moving_driver_payload(drivers: list[Driver], requests: list[RideRequest]) -> list[dict]:
        if not drivers:
            return []

        targets = requests or []
        moving_drivers = []
        for index, driver in enumerate(drivers[: FleetMapFactory._MAX_ANIMATED_DRIVERS]):
            target = targets[index % len(targets)] if targets else None
            target_lat = target.pickup_x if target else driver.current_x + 0.015
            target_lon = target.pickup_y if target else driver.current_y + 0.018
            moving_drivers.append(
                {
                    "id": driver.id,
                    "name": driver.name,
                    "status": driver.status,
                    "start": [driver.current_x, driver.current_y],
                    "target": [target_lat, target_lon],
                    "targetLabel": f"pickup #{target.id}" if target else "simulated patrol point",
                }
            )
        return moving_drivers

    @staticmethod
    def _animation_styles() -> str:
        return """
        <style>
            .fleet-car {
                width: 22px;
                height: 22px;
                border-radius: 50%;
                background: #16a34a;
                border: 3px solid #ffffff;
                box-shadow: 0 2px 8px rgba(0, 0, 0, 0.35);
            }
            .fleet-car.busy { background: #f97316; }
            .fleet-car.offline { background: #6b7280; }
            .fleet-route {
                background: rgba(255,255,255,0.92);
                color: #1f2937;
                padding: 6px 9px;
                border-radius: 4px;
                border: 1px solid #d1d5db;
                font: 12px Segoe UI, Arial, sans-serif;
            }
        </style>
        """

    @staticmethod
    def _animation_script(map_name: str, drivers: list[dict]) -> str:
        payload = json.dumps(drivers)
        return f"""
        <script>
            (function() {{
                function startFleetAnimation() {{
                    try {{
                        const map = window["{map_name}"];
                        if (!map || !window.L) {{
                            window.setTimeout(startFleetAnimation, 400);
                            return;
                        }}
                        const drivers = {payload};
                        const fallbackColor = "#9ca3af";
                        const routeColor = "#2563eb";

                        const info = L.control({{ position: "topright" }});
                        info.onAdd = function() {{
                            const div = L.DomUtil.create("div", "fleet-route");
                            div.innerHTML = "Drivers moving on OSRM road routes";
                            return div;
                        }};
                        info.addTo(map);

                        function iconFor(status) {{
                            return L.divIcon({{
                                className: "",
                                html: `<div class="fleet-car ${{status}}"></div>`,
                                iconSize: [22, 22],
                                iconAnchor: [11, 11]
                            }});
                        }}

                        function fallbackRoute(driver) {{
                            return [driver.start, driver.target];
                        }}

                        function densify(route) {{
                            const dense = [];
                            for (let i = 0; i < route.length - 1; i++) {{
                                const [aLat, aLon] = route[i];
                                const [bLat, bLon] = route[i + 1];
                                const steps = Math.max(8, Math.ceil(map.distance(route[i], route[i + 1]) / 18));
                                for (let step = 0; step < steps; step++) {{
                                    const t = step / steps;
                                    dense.push([
                                        aLat + (bLat - aLat) * t,
                                        aLon + (bLon - aLon) * t
                                    ]);
                                }}
                            }}
                            dense.push(route[route.length - 1]);
                            return dense;
                        }}

                        async function roadRoute(driver) {{
                            const [startLat, startLon] = driver.start;
                            const [targetLat, targetLon] = driver.target;
                            const url = `https://router.project-osrm.org/route/v1/driving/${{startLon}},${{startLat}};${{targetLon}},${{targetLat}}?overview=full&geometries=geojson`;
                            const response = await fetch(url);
                            if (!response.ok) {{
                                throw new Error("OSRM route request failed");
                            }}
                            const data = await response.json();
                            const coordinates = data.routes && data.routes[0] && data.routes[0].geometry
                                ? data.routes[0].geometry.coordinates
                                : [];
                            if (coordinates.length < 2) {{
                                throw new Error("OSRM returned no route geometry");
                            }}
                            return coordinates.map(function(point) {{
                                return [point[1], point[0]];
                            }});
                        }}

                        function animate(marker, route, offset) {{
                            const denseRoute = densify(route);
                            let index = 0;
                            window.setInterval(function() {{
                                marker.setLatLng(denseRoute[index]);
                                index = (index + 1) % denseRoute.length;
                            }}, 90 + offset);
                        }}

                        drivers.forEach(function(driver, offset) {{
                            const marker = L.marker(driver.start, {{ icon: iconFor(driver.status) }})
                                .bindTooltip(`${{driver.name}} moving to ${{driver.targetLabel}}`)
                                .addTo(map);

                            roadRoute(driver)
                                .then(function(route) {{
                                    L.polyline(route, {{ color: routeColor, weight: 4, opacity: 0.55 }}).addTo(map);
                                    animate(marker, route, offset * 12);
                                }})
                                .catch(function() {{
                                    const route = fallbackRoute(driver);
                                    L.polyline(route, {{ color: fallbackColor, weight: 3, opacity: 0.45, dashArray: "8 8" }}).addTo(map);
                                    animate(marker, route, offset * 12);
                                }});
                        }});
                    }} catch (error) {{
                        console.error("Fleet animation failed:", error);
                    }}
                }}

                if (document.readyState === "loading") {{
                    document.addEventListener("DOMContentLoaded", startFleetAnimation);
                }} else {{
                    startFleetAnimation();
                }}
            }})();
        </script>
        """
