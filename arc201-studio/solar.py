"""Solar geometry for Abuja (apparent solar time)."""
import math
import model as M

D2R = math.pi / 180


def declination(n):
    """Cooper's formula; n = day of year."""
    return 23.45 * math.sin(D2R * 360 * (284 + n) / 365)


def sun(decl, hour, lat=M.LAT):
    """Returns (altitude, azimuth-from-north-clockwise) in degrees."""
    H = 15 * (hour - 12)
    p, d, h = lat * D2R, decl * D2R, H * D2R
    sa = math.sin(p) * math.sin(d) + math.cos(p) * math.cos(d) * math.cos(h)
    alt = math.asin(max(-1, min(1, sa)))
    ca = (math.sin(d) - math.sin(alt) * math.sin(p)) / (math.cos(alt) * math.cos(p))
    az = math.acos(max(-1, min(1, ca))) / D2R
    if H > 0:
        az = 360 - az
    return alt / D2R, az


def sunrise_az(decl, lat=M.LAT):
    c = math.sin(decl * D2R) / math.cos(lat * D2R)
    return math.acos(c) / D2R        # azimuth of sunrise (from N), sunset = 360 - this


def noon_alt(decl, lat=M.LAT):
    return 90 - abs(lat - decl)


def day_length(decl, lat=M.LAT):
    c = -math.tan(lat * D2R) * math.tan(decl * D2R)
    return 2 * math.acos(c) / D2R / 15


# 21st of each month -> day of year
DAYS = {"Jan": 21, "Feb": 52, "Mar": 80, "Apr": 111, "May": 141, "Jun": 172,
        "Jul": 202, "Aug": 233, "Sep": 264, "Oct": 294, "Nov": 325, "Dec": 355}
SOLSTICE_JUN, EQUINOX, SOLSTICE_DEC = 23.44, 0.0, -23.44


def profile_angle(alt, az, facade_normal_az):
    """Vertical shadow angle on a facade facing facade_normal_az."""
    dz = (az - facade_normal_az) * D2R
    if math.cos(dz) <= 0:
        return None
    return math.atan(math.tan(alt * D2R) / math.cos(dz)) / D2R


if __name__ == "__main__":
    for nm, d in (("Jun", SOLSTICE_JUN), ("Eq", EQUINOX), ("Dec", SOLSTICE_DEC)):
        print(nm, "noon alt", round(noon_alt(d), 1), "rise az", round(sunrise_az(d), 1),
              "day", round(day_length(d), 2))
    # dates of overhead sun
    for n in range(1, 366):
        if abs(declination(n) - M.LAT) < 0.2:
            print("overhead ~ day", n)
