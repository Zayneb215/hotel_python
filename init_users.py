import pickle

with open("users.dat", "wb") as f:
    pickle.dump({}, f)

print("✅ users.dat créé !")
