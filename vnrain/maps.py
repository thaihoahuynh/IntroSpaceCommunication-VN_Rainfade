"""Read the ITU-R digital maps and interpolate them at a site.

Owner: B.
- P.837-8: R0.01 (mm/h, 1-min integration), 0.125 deg grid
- P.839-4: h0 (km), 1.5 deg grid; rain height hR = h0 + 0.36 km
- Bilinear interpolation as in ITU-R P.1144.
"""


def rain_rate_001(lat, lon):
    """R0.01 (mm/h) at (lat, lon) from the P.837-8 map."""
    raise NotImplementedError("maps.rain_rate_001 - B writes this")


def rain_height(lat, lon):
    """hR = h0 + 0.36 (km) at (lat, lon) from the P.839-4 map."""
    raise NotImplementedError("maps.rain_height - B writes this")
