# stats.py
# simple helper to compute counts per room type (for plotting)
from collections import Counter
from init_rooms import chambres
from utils import load_reservations

def reservations_par_type():
    # map chambre_id -> type
    id_to_type = {c["id"]: c["type"] for c in chambres}
    res = load_reservations()
    types = [ id_to_type.get(r.get("chambre_id"), "Inconnu") for r in res ]
    c = Counter(types)
    # return two lists for plotting
    labels = list(c.keys())
    values = [c[l] for l in labels]
    return labels, values
