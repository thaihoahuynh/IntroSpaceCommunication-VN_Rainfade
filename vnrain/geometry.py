"""Look angles from an earth station to a geostationary satellite (Lecture 3).

Owner: B.  To be written in week 1 of the compressed plan.

Formulas (angles in degrees in the inputs/outputs, radians inside the trig calls):
    dlon      = sat_lon - lon
    cos(gam)  = cos(lat) * cos(dlon)                    central angle gamma
    elev      = atan( (cos(gam) - Re/r) / sin(gam) )    Re/r = 6378.137 / 42164.17
    A         = atan( tan(dlon) / sin(lat) )
    az        = 180 - A      (northern hemisphere, satellite to the east)
    d         = sqrt(Re**2 + r**2 - 2*Re*r*cos(gam))    slant range (km)

Expected values for checking: Ha Noi  elev ~ 51.5 deg, az ~ 126 deg
                              HCMC IU elev ~ 58.1 deg, az ~ 112 deg
"""
RE_KM = 6378.137      # Earth equatorial radius (km)
R_GEO_KM = 42164.17   # geostationary orbit radius (km)
SAT_LON_DEG = 132.0   # VINASAT-1


def look_angles(lat, lon, sat_lon=SAT_LON_DEG):
    """Return (elevation_deg, azimuth_deg, slant_range_km). Works on numbers or numpy arrays."""
    raise NotImplementedError("geometry.look_angles - B writes this")
