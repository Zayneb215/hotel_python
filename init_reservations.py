import pickle

with open("reservations.dat", "wb") as f:
    pickle.dump([], f)

print("✅ reservations.dat créé !")
