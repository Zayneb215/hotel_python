# main.py
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
from PIL import Image, ImageTk
from datetime import date, datetime
import sqlite3
from init_rooms import chambres
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg



DB_FILE = "base.db"

# ---------- SQLite ----------
def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    # Users
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT,
            nom TEXT,
            prenom TEXT,
            cin TEXT,
            email TEXT,
            tel TEXT
        )
    """)
    # Reservations
    c.execute("""
        CREATE TABLE IF NOT EXISTS reservations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            chambre_id INTEGER,
            date_debut TEXT,
            date_fin TEXT
        )
    """)
    conn.commit()
    conn.close()

def register_user(info):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    try:
        c.execute("INSERT INTO users (username,password,nom,prenom,cin,email,tel) VALUES (?,?,?,?,?,?,?)",
                  (info['username'], info['password'], info['Nom'], info['Prénom'],
                   info['CIN'], info['Email'], info['Téléphone']))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def login_user(username,password):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE username=? AND password=?", (username,password))
    user = c.fetchone()
    conn.close()
    return user

def add_reservation(username, chambre_id, d_start, d_end):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    # vérifier disponibilité
    c.execute("SELECT * FROM reservations WHERE chambre_id=? AND NOT (date_fin<? OR date_debut>?)",
              (chambre_id, d_start, d_end))
    conflict = c.fetchone()
    if conflict:
        conn.close()
        return False
    c.execute("INSERT INTO reservations (username,chambre_id,date_debut,date_fin) VALUES (?,?,?,?)",
              (username,chambre_id,d_start,d_end))
    conn.commit()
    conn.close()
    return True

def get_user_reservations(username):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT * FROM reservations WHERE username=?", (username,))
    rows = c.fetchall()
    conn.close()
    return rows

def annuler_reservation(res_id):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("DELETE FROM reservations WHERE id=?", (res_id,))
    conn.commit()
    conn.close()

def reservations_stats():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT chambre_id, COUNT(*) FROM reservations GROUP BY chambre_id")
    data = c.fetchall()
    stats = {}
    for cid,count in data:
        ch = next((ch for ch in chambres if ch['id']==cid), None)
        if ch:
            stats[ch['type']] = stats.get(ch['type'],0)+count
    conn.close()
    return stats

# ---------- App ----------
class HotelApp:
    def __init__(self):
        init_db()
        self.root = tk.Tk()
        self.root.title("🏨 Hôtel Luxe")
        self.root.geometry("1200x750")
        self.current_user = None
        self.frames = {}

        self.build_navbar()
        self.build_frames()
        self.show_frame("Accueil")
        self.root.mainloop()

    def build_navbar(self):
        self.navbar = tk.Frame(self.root, bg="white", height=40)
        self.navbar.pack(fill='x', side='top')
        self.nav_buttons = {}
        buttons = [("Accueil","Accueil"),
                   ("Connexion/Inscription","Connexion"),
                   ("Chambres","Chambres"),
                   ("Reservation","Reservation"),
                   ("Stat","Stat")]
        for txt,fname in buttons:
            b = tk.Button(self.navbar,text=txt,bg="black",fg="black",bd=0,
                          command=lambda f=fname:self.show_frame(f))
            b.pack(side='left', padx=10, pady=5)
            self.nav_buttons[fname] = b
        # Déconnexion bouton
        self.btn_logout = tk.Button(self.navbar,text="Déconnexion",bg="#DC3545",fg="black",bd=0,
                                    command=self.deconnexion)
        self.btn_logout.pack(side='right', padx=10, pady=5)
        self.btn_logout.pack_forget()  # cacher au début

    def build_frames(self):
        # Accueil
        f = tk.Frame(self.root,bg="white")
        f.place(x=0,y=40,relwidth=1,relheight=1)
        self.frames["Accueil"]=f
        self.build_accueil(f)

        # Connexion
        f = tk.Frame(self.root,bg="white")
        f.place(x=0,y=40,relwidth=1,relheight=1)
        self.frames["Connexion"]=f
        self.build_connexion(f)

        # Chambres
        f = tk.Frame(self.root,bg="black")
        f.place(x=0,y=40,relwidth=1,relheight=1)
        self.frames["Chambres"]=f
        self.build_chambres(f)

        # Reservation
        f = tk.Frame(self.root,bg="black")
        f.place(x=0,y=40,relwidth=1,relheight=1)
        self.frames["Reservation"]=f
        self.build_reservation(f)

        # Stat
        f = tk.Frame(self.root,bg="black")
        f.place(x=0,y=40,relwidth=1,relheight=1)
        self.frames["Stat"]=f
        self.build_stat(f)

    def show_frame(self,name):
        for f in self.frames.values():
            f.lower()
        self.frames[name].lift()
        if name=="Chambres": self.refresh_chambres()
        if name=="Reservation": self.refresh_reservation()
        if name=="Stat": self.refresh_stat()

    # ---------- Accueil ----------
    def build_accueil(self,f):
        try:
            img = Image.open("images/hotel-presidente-4s.jpg").resize((1000,300))
            photo = ImageTk.PhotoImage(img)
            lbl = tk.Label(f,image=photo)
            lbl.image = photo
            lbl.pack(pady=10)
        except:
            tk.Label(f,text="🏨 Hôtel BelSun",font=("Arial",28,"bold")).pack(pady=10)

        tk.Label(f,text="🏨 Hôtel BelSun",font=("Arial",28,"bold")).pack(pady=5)
        desc = ("Bienvenue à l'Hôtel BelSun, un établissement 4 étoiles situé en plein centre-ville de Tunis. "
                "Nous proposons un service exceptionnel 24/7, un restaurant gastronomique, un spa moderne, "
                "une piscine intérieure chauffée, un centre d'affaires et des activités pour toute la famille. "
                "Profitez d'un wifi haut débit gratuit et d'un parking sécurisé pour un séjour confortable et mémorable.")
        tk.Label(f,text=desc,font=("Arial",13),wraplength=1000,justify="left").pack(pady=10)

        # Caractéristiques
        features = [("🏊 Piscine","Piscine intérieure chauffée ouverte toute l'année"),
                    ("🍽️ Restaurant","Cuisine gastronomique avec produits locaux"),
                    ("💆 Spa","Centre de bien-être avec soins traditionnels"),
                    ("💼 Business","Centre d'affaires équipé 24h/24"),
                    ("👨‍👩‍👧‍👦 Famille","Services et activités dédiés aux familles"),
                    ("🚗 Parking","Parking sécurisé gratuit pour tous les clients")]
        frame_feat = tk.Frame(f)
        frame_feat.pack(pady=20)
        for i,(t,d) in enumerate(features):
            card = tk.Frame(frame_feat,relief="solid",bd=1,padx=10,pady=10)
            card.grid(row=i//3,column=i%3,padx=5,pady=5)
            tk.Label(card,text=t,font=("Arial",11,"bold")).pack()
            tk.Label(card,text=d,font=("Arial",9),wraplength=200).pack()

    # ---------- Connexion / Inscription ----------
    def build_connexion(self,f):
        # Login
        frame_login = tk.LabelFrame(f,text="Connexion", padx=20, pady=20)
        frame_login.pack(pady=10, fill='x', padx=20)
        tk.Label(frame_login,text="Nom utilisateur").grid(row=0,column=0)
        self.username_entry = tk.Entry(frame_login)
        self.username_entry.grid(row=0,column=1,padx=5,pady=5)
        tk.Label(frame_login,text="Mot de passe").grid(row=1,column=0)
        self.password_entry = tk.Entry(frame_login,show="*")
        self.password_entry.grid(row=1,column=1,padx=5,pady=5)
        tk.Button(frame_login,text="Se connecter",bg="#28A745",fg="black",
                  command=self.connexion_user).grid(row=2,column=0,columnspan=2,pady=10)

        # Inscription
        frame_reg = tk.LabelFrame(f,text="Créer un compte", padx=20, pady=20)
        frame_reg.pack(pady=10, fill='x', padx=20)
        self.infos_ins = {}
        labels = ["Nom","Prénom","CIN","Email","Téléphone","username","password"]
        for i,lbl in enumerate(labels):
            tk.Label(frame_reg,text=lbl).grid(row=i,column=0,sticky="w")
            self.infos_ins[lbl] = tk.Entry(frame_reg)
            self.infos_ins[lbl].grid(row=i,column=1,padx=5,pady=5)
        tk.Button(frame_reg,text="S'inscrire",bg="#17A2B8",fg="black",
                  command=self.creer_compte_user).grid(row=len(labels),column=0,columnspan=2,pady=10)

    def connexion_user(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        user = login_user(username,password)
        if user:
            self.current_user = username
            messagebox.showinfo("Bienvenue",f"Bienvenue {username} !")
            self.username_entry.delete(0,'end')
            self.password_entry.delete(0,'end')
            self.btn_logout.pack(side='right', padx=10, pady=5)
            self.show_frame("Accueil")
        else:
            messagebox.showerror("Erreur","Identifiants incorrects")

    def creer_compte_user(self):
        info = {k:v.get().strip() for k,v in self.infos_ins.items()}
        if any(v=="" for v in info.values()):
            messagebox.showwarning("Attention","Tous les champs doivent être remplis")
            return
        if register_user(info):
            messagebox.showinfo("Succès","Compte créé avec succès !")
            for v in self.infos_ins.values():
                v.delete(0,'end')
        else:
            messagebox.showerror("Erreur","Nom d'utilisateur déjà utilisé")

    def deconnexion(self):
        self.current_user = None
        self.btn_logout.pack_forget()
        messagebox.showinfo("Déconnexion","Vous êtes déconnecté")
        self.show_frame("Accueil")

    # ---------- Chambres ----------
    def build_chambres(self,f):
        self.ch_frame = tk.Frame(f)
        self.ch_frame.pack(fill='both', expand=True)

    def refresh_chambres(self):
        for w in self.ch_frame.winfo_children():
            w.destroy()
        canvas = tk.Canvas(self.ch_frame)
        scrollbar = ttk.Scrollbar(self.ch_frame, orient="vertical", command=canvas.yview)
        scroll_frame = ttk.Frame(canvas)
        scroll_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0,0), window=scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        for i,ch in enumerate(chambres):
            f = tk.Frame(scroll_frame, relief="solid", bd=1, padx=10, pady=10)
            f.grid(row=i, column=0, sticky="ew", padx=10, pady=5)
            try:
                img = Image.open(ch["image_path"]).resize((200,150))
                photo = ImageTk.PhotoImage(img)
                lbl_img = tk.Label(f,image=photo)
                lbl_img.image = photo
                lbl_img.grid(row=0,column=0,rowspan=4,padx=5,pady=5)
            except:
                pass
            tk.Label(f,text=f"🛏️ {ch['type']} | 💰 {ch['prix']}€/nuit", font=("Arial",12,"bold")).grid(row=0,column=1,sticky="w")
            tk.Label(f,text=ch['description'],wraplength=400,justify="left").grid(row=1,column=1,sticky="w")
            tk.Label(f,text="🎯 Équipements: "+", ".join(ch['equipements']), wraplength=400, justify="left", fg="#6C757D").grid(row=2,column=1,sticky="w")
            tk.Label(f,text=f"🛏️ {ch['lit']} | 🌅 {ch['vue']}", font=("Arial",10)).grid(row=3,column=1,sticky="w")
            # Bouton réserver
            tk.Button(f,text="Réserver",bg="#28A745",fg="black",
                      command=lambda cid=ch['id']: self.reserver(cid)).grid(row=0,column=2,rowspan=4,padx=5,pady=5)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    # ---------- Reservation ----------
    def build_reservation(self,f):
        self.res_frame = tk.Frame(f)
        self.res_frame.pack(fill='both', expand=True)

    def refresh_reservation(self):
        for w in self.res_frame.winfo_children():
            w.destroy()
        if not self.current_user:
            tk.Label(self.res_frame, text="🔐 Connectez-vous pour réserver").pack()
            return
        
        user_res = get_user_reservations(self.current_user)
        for r in user_res:
            ch = next((c for c in chambres if c['id']==r[2]), None)
            if ch:
                f = tk.Frame(self.res_frame,relief="solid",bd=1,padx=10,pady=10)
                f.pack(fill="x", pady=5)
                tk.Label(f,text=f"🛏️ {ch['type']} | {r[3]} → {r[4]}", font=("Arial",12,"bold")).grid(row=0,column=0,sticky="w")
                tk.Button(f,text="❌ Annuler",bg="#DC3545",fg="black",
                          command=lambda rid=r[0]: self.annuler(rid)).grid(row=0,column=1,padx=5)

    def reserver_demo(self):
        messagebox.showinfo("Info","Vous pouvez réserver depuis la page Chambres en cliquant sur 'Réserver'")

    def reserver(self,ch_id):
        if not self.current_user:
            messagebox.showwarning("Attention","Connectez-vous d'abord")
            return
        d_start = simpledialog.askstring("Date début","jj/mm/aaaa")
        d_end = simpledialog.askstring("Date fin","jj/mm/aaaa")
        try:
            start_dt = datetime.strptime(d_start, "%d/%m/%Y").date()
            end_dt = datetime.strptime(d_end, "%d/%m/%Y").date()
        except:
            messagebox.showerror("Erreur","Format date incorrect")
            return
        today = date.today()
        if start_dt < today:
            messagebox.showerror("Erreur","Date début doit être >= aujourd'hui")
            return
        if end_dt < start_dt:
            messagebox.showerror("Erreur","Date fin doit être >= date début")
            return
        if add_reservation(self.current_user,ch_id,start_dt.isoformat(),end_dt.isoformat()):
            messagebox.showinfo("Succès","Réservation enregistrée")
        else:
            messagebox.showwarning("Attention","Chambre déjà réservée à ces dates")
        self.refresh_reservation()

    def annuler(self,res_id):
        annuler_reservation(res_id)
        messagebox.showinfo("Succès","Réservation annulée")
        self.refresh_reservation()

    # ---------- Stat ----------
    def build_stat(self,f):
        self.stat_frame = tk.Frame(f)
        self.stat_frame.pack(fill='both', expand=True)

    def refresh_stat(self):
        for w in self.stat_frame.winfo_children():
            w.destroy()
        stats = reservations_stats()
        if not stats:
            tk.Label(self.stat_frame,text="Aucune réservation").pack()
            return
        fig, ax = plt.subplots(figsize=(6,4))
        types = list(stats.keys())
        counts = list(stats.values())
        ax.bar(types, counts, color='skyblue', edgecolor='black')  # مستطيلات واضحة
        ax.set_title("Nombre de réservations par type de chambre")
        ax.set_ylabel("Nombre de réservations")
        ax.set_xlabel("Type de chambre")
        canvas = FigureCanvasTkAgg(fig, master=self.stat_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill='both', expand=True)

if __name__=="__main__":
    HotelApp()
