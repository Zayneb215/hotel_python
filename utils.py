# utils.py
import json
import os
from init_rooms import chambres
from datetime import date

USERS_FILE = "users.dat"
RESERVATIONS_FILE = "reservations.dat"

# -------- JSON par ligne --------
def read_json_lines(filename):
    data = []
    if not os.path.exists(filename):
        return data
    with open(filename,"r",encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                data.append(json.loads(line))
            except:
                continue
    return data

def append_json_line(filename,obj):
    with open(filename,"a",encoding="utf-8") as f:
        f.write(json.dumps(obj,ensure_ascii=False)+"\n")

def save_json_lines(filename,objs):
    with open(filename,"w",encoding="utf-8") as f:
        for o in objs:
            f.write(json.dumps(o,ensure_ascii=False)+"\n")

# -------- Utilisateurs --------
def creer_compte(info_user):
    users = read_json_lines(USERS_FILE)
    if any(u.get("username")==info_user.get("username") for u in users):
        return False
    append_json_line(USERS_FILE, info_user)
    return True

def connexion(username,password):
    users = read_json_lines(USERS_FILE)
    for u in users:
        if u.get("username")==username and u.get("password")==password:
            return True
    return False

# -------- Réservations --------
def reserver_chambre(username,chambre_id,d_start,d_end):
    resv = read_json_lines(RESERVATIONS_FILE)
    today = date.today().isoformat()
    # Vérifier réservation existante aujourd'hui pour ce user + chambre
    for r in resv:
        if r.get("username")==username and r.get("chambre_id")==chambre_id:
            if r.get("date_debut") <= today <= r.get("date_fin"):
                return False
    new_res = {
        "id": len(resv)+1,
        "username": username,
        "chambre_id": chambre_id,
        "date_debut": d_start,
        "date_fin": d_end
    }
    append_json_line(RESERVATIONS_FILE,new_res)
    return True

def get_reservations_utilisateur(username):
    resv = read_json_lines(RESERVATIONS_FILE)
    return [r for r in resv if r.get("username")==username]

def annuler_reservation(res_id):
    resv = read_json_lines(RESERVATIONS_FILE)
    resv = [r for r in resv if r.get("id")!=res_id]
    save_json_lines(RESERVATIONS_FILE,resv)

def get_chambre_par_id(ch_id):
    for ch in chambres:
        if ch["id"]==ch_id:
            return ch
    return None

# -------- Stats --------
def reservations_par_type():
    resv = read_json_lines(RESERVATIONS_FILE)
    stats = {}
    for r in resv:
        ch = get_chambre_par_id(r.get("chambre_id"))
        if ch:
            stats[ch["type"]] = stats.get(ch["type"],0)+1
    labels = list(stats.keys())
    values = list(stats.values())
    return labels, values
