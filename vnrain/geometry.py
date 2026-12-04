"""Look angles from an earth station to a geostationary satellite.

Method and notation follow Lecture 3 (Roddy, Satellite Communications, ch. 3):
    B   = lon_E - lon_SS                     (deg; negative: satellite east of station)
    b   = arccos(cos B * cos lat_E)          central angle
    A   = arcsin(sin|B| / sin b)             auxiliary azimuth angle
    Az  = 180 - A                            case lat_E > 0, B < 0 (all Vietnamese sites)
    d   = sqrt(R^2 + aGSO^2 - 2 R aGSO cos b)
    El  = arccos(aGSO * sin b / d)
Checks: Lecture 3 Example 3.1 (Az = 162.9 deg), Example 3.2 (d = 37 215 km, El = 48 deg).
"""
import numpy as np

R_KM = 6371.0         # mean Earth radius used in Lecture 3 (km)
A_GSO_KM = 42164.0    # geostationary orbit radius (km)
SAT_LON_DEG = 132.0   # VINASAT-1 (deg E)


def look_angles(lat, lon, sat_lon=SAT_LON_DEG):
    """Return (elevation_deg, azimuth_deg, slant_range_km); works on numbers or numpy arrays."""
    lat_r = np.radians(lat)                                   # đổi độ -> radian
    B = np.radians(lon - sat_lon)                             # B = λ_trạm − λ_vệ tinh (<0: vệ tinh ở phía đông)
    b = np.arccos(np.cos(B) * np.cos(lat_r))                  # góc ở tâm Trái Đất
    A = np.degrees(np.arcsin(np.abs(np.sin(B)) / np.sin(b)))  # góc phụ A
    az = np.where(B < 0, 180.0 - A, 180.0 + A)                # bắc bán cầu: B<0 -> 180−A, B>0 -> 180+A
    d = np.sqrt(R_KM**2 + A_GSO_KM**2 - 2 * R_KM * A_GSO_KM * np.cos(b))  # định lý cos
    el = np.degrees(np.arccos(A_GSO_KM / d * np.sin(b)))      # góc ngẩng
    return el, az, d