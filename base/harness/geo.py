"""Approximate map positions for the web interface. Display only: the agent never sees these, and no check uses them.

The listing addresses are fictional, so each pin sits at the centre of its neighborhood, nudged slightly per
listing so two listings in one neighborhood don't overlap. The page labels them "approximate".
"""
import hashlib

OFFICE = {"name": "Office (Bryant Park)", "lat": 40.7536, "lng": -73.9832}

NEIGHBORHOODS = {
    "astoria": (40.7644, -73.9235), "hell's kitchen": (40.7638, -73.9918), "long island city": (40.7447, -73.9485),
    "bed-stuy": (40.6872, -73.9418), "upper west side": (40.7990, -73.9680), "harlem": (40.8240, -73.9440),
    "crown heights": (40.6694, -73.9422), "williamsburg": (40.7174, -73.9600), "murray hill": (40.7479, -73.9757),
    "park slope": (40.6710, -73.9814), "sunnyside": (40.7433, -73.9196), "washington heights": (40.8440, -73.9390),
    "greenpoint": (40.7300, -73.9540), "east village": (40.7265, -73.9815), "ridgewood": (40.7043, -73.9056),
    "inwood": (40.8677, -73.9212), "chelsea": (40.7465, -74.0014), "bushwick": (40.6958, -73.9171),
    "prospect heights": (40.6775, -73.9692), "upper east side": (40.7736, -73.9566),
    "midtown east": (40.7527, -73.9707), "jackson heights": (40.7557, -73.8831), "fort greene": (40.6889, -73.9766),
}


def locate(lid, address):
    """(lat, lng) for a listing, from the neighborhood named in its address; None if it isn't known."""
    low = address.lower()
    for name, (lat, lng) in NEIGHBORHOODS.items():
        if name in low:
            h = hashlib.md5(lid.encode()).digest()
            return lat + (h[0] - 128) / 128 * 0.004, lng + (h[1] - 128) / 128 * 0.004
    return None
