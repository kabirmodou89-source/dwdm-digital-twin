"""Référentiel des sites et des liens du backbone DWDM national fictif (Sénégal).

Toutes les distances sont FICTIVES mais réalistes : longueurs de fibre posée
le long des routes nationales (≈ distance routière + 10 à 15 % de surlongueur).
Coordonnées GPS approximatives des villes (utilisées pour la carte).

Auteur : Ing. Kabir KA (2026) · DWDM Digital Twin · licence BSD 3-Clause
"""

# name: (latitude, longitude, role)  role = "ROADM" ou "ILA"
SITES = {
    "Dakar":        (14.6928, -17.4467, "ROADM"),
    "Thies":        (14.7910, -16.9359, "ROADM"),
    "Mbour":        (14.4198, -16.9640, "ILA"),
    "Fatick":       (14.3390, -16.4111, "ILA"),
    "Kaolack":      (14.1652, -16.0726, "ROADM"),
    "Kaffrine":     (14.1059, -15.5508, "ILA"),
    "Koungheul":    (13.9833, -14.8000, "ILA"),
    "Tambacounda":  (13.7707, -13.6673, "ROADM"),
    "Goudiry":      (14.1833, -12.7167, "ILA"),
    "Kidira":       (14.4600, -12.2100, "ROADM"),
    "Louga":        (15.6144, -16.2286, "ILA"),
    "Saint-Louis":  (16.0179, -16.4896, "ROADM"),
    "Richard-Toll": (16.4625, -15.7000, "ILA"),
    "Ndioum":       (16.5130, -14.6470, "ILA"),
    "Thilogne":     (15.9300, -13.5800, "ILA"),
    "Matam":        (15.6559, -13.2554, "ROADM"),
    "Kanel":        (15.4920, -13.1760, "ILA"),
    "Bakel":        (14.9030, -12.4580, "ILA"),
    # --- Extension nationale ---
    "Touba":        (14.8500, -15.8833, "ROADM"),
    "Diourbel":     (14.6550, -16.2314, "ILA"),
    "Linguere":     (15.3950, -15.1190, "ILA"),
    "Ranerou":      (15.3000, -13.9667, "ILA"),
    "Ziguinchor":   (12.5833, -16.2719, "ROADM"),
    "Nioro du Rip": (13.7500, -15.8000, "ILA"),
    "Bounkiling":   (13.0420, -15.7000, "ILA"),
    "Kolda":        (12.8833, -14.9500, "ROADM"),
    "Tanaff":       (12.7300, -15.5800, "ILA"),
    "Velingara":    (13.1500, -14.1167, "ILA"),
    "Kedougou":     (12.5556, -12.1744, "ROADM"),
    "Dialakoto":    (13.3333, -13.3000, "ILA"),
    "Mako":         (12.8670, -12.3500, "ILA"),
}

# Liaisons ROADM <-> ROADM (= sections de multiplexage, OMS).
# Chaque OMS = suite de villes ; une portée (span) de fibre entre deux villes
# consécutives ; un amplificateur en ligne (ILA) dans chaque ville intermédiaire.
# Longueurs en km, fibre G.652 (SSMF).
OMS = {
    # --- Axe principal sud ---
    "Dakar-Kaolack":       (["Dakar", "Mbour", "Fatick", "Kaolack"],        [85, 75, 62]),
    "Kaolack-Tambacounda": (["Kaolack", "Kaffrine", "Koungheul", "Tambacounda"], [68, 92, 108]),
    "Tambacounda-Kidira":  (["Tambacounda", "Goudiry", "Kidira"],           [112, 88]),
    # --- Route de secours nord (fleuve) ---
    "Dakar-Thies":         (["Dakar", "Thies"],                              [72]),
    "Thies-Saint-Louis":   (["Thies", "Louga", "Saint-Louis"],              [98, 78]),
    "Saint-Louis-Matam":   (["Saint-Louis", "Richard-Toll", "Ndioum", "Thilogne", "Matam"], [106, 115, 104, 64]),
    "Matam-Kidira":        (["Matam", "Kanel", "Bakel", "Kidira"],          [61, 96, 70]),
    # --- Extension nationale ---
    "Thies-Touba":         (["Thies", "Diourbel", "Touba"],                 [82, 60]),
    "Touba-Kaolack":       (["Touba", "Kaolack"],                           [118]),
    "Touba-Matam":         (["Touba", "Linguere", "Ranerou", "Matam"],      [108, 115, 92]),   # route du Ferlo
    "Kaolack-Ziguinchor":  (["Kaolack", "Nioro du Rip", "Bounkiling", "Ziguinchor"], [62, 112, 95]),  # Transgambienne
    "Ziguinchor-Kolda":    (["Ziguinchor", "Tanaff", "Kolda"],              [95, 92]),
    "Kolda-Tambacounda":   (["Kolda", "Velingara", "Tambacounda"],          [112, 105]),
    "Tambacounda-Kedougou": (["Tambacounda", "Dialakoto", "Mako", "Kedougou"], [78, 88, 70]),  # antenne non protégée
}

# Familles de liaisons (couleurs des cartes)
AXIS = {
    "Dakar-Kaolack": "sud", "Kaolack-Tambacounda": "sud", "Tambacounda-Kidira": "sud",
    "Dakar-Thies": "nord", "Thies-Saint-Louis": "nord", "Saint-Louis-Matam": "nord", "Matam-Kidira": "nord",
    "Thies-Touba": "centre", "Touba-Kaolack": "centre", "Touba-Matam": "centre",
    "Kaolack-Ziguinchor": "casamance", "Ziguinchor-Kolda": "casamance", "Kolda-Tambacounda": "casamance",
    "Tambacounda-Kedougou": "antenne",
}

# Paramètres fibre G.652 (fin de vie non incluse ici : voir épisode 3)
FIBER = {
    "type_variety": "SSMF",
    "loss_coef": 0.22,      # dB/km : câble terrestre posé, épissures incluses
    "con_in": 0.5,          # dB : connecteur/ODF en entrée de span
    "con_out": 0.5,         # dB : connecteur/ODF en sortie de span
    "pmd_coef": 1.265e-15,  # s/sqrt(m)
}
