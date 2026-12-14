# Post LinkedIn : épisode 1

**Visuel** : `results/ep01/fig1_carte_reseau.png` (carte), puis `fig2_evolution_gsnr.png` en 2e image.

---

Et si on construisait le jumeau numérique d'un backbone optique sénégalais ? 🇸🇳

Je lance une série en 8 épisodes : « TERANGA-NET, jumeau numérique d'un backbone DWDM : de la planification à la supervision ».
Un réseau DWDM national fictif, de Dakar à Kidira et de Saint-Louis à Ziguinchor, entièrement simulé sur PC, avec des outils
open source. Aucun matériel optique.

📍 Épisode 1 : est-ce que le signal arrive ?

Le réseau :
→ 11 sites ROADM, de Dakar à Kédougou
→ un axe sud de 690 km par Kaolack et Tambacounda, vers le Mali
→ des routes alternatives par Touba et le Ferlo, le fleuve et la Casamance
→ fibre G.652, 34 spans de 60 à 118 km, un amplificateur dans chaque ville étape

Avec GNPy (Telecom Infra Project), j'ai calculé le GSNR de chaque liaison et du service
Dakar → Kidira :

✅ Nominal (sud) : 20,2 dB
✅ Après une coupure entre Kaffrine et Koungheul, restauration par Touba et le Ferlo : 19,6 dB

66 km de plus, un span de plus… et seulement 0,6 dB perdu.

Ce que ça veut dire :
• le 100G passe partout, très confortablement
• le 200G passe, avec 1,6 dB de marge en secours
• le 400G ne passe pas de bout en bout

👉 Épisode 2 : choisir le bon format (100G, 200G, 400G) pour chaque demande, en nominal
et en secours.

Le code est en open source, reproductible en 3 commandes sous Linux : lien en commentaire.

Vous êtes ingénieur transmission ? Quel GSNR minimum visez-vous pour du 200G en exploitation ?

#TERANGANET #DWDM #Optique #Télécoms #GNPy #TelecomInfraProject #Sénégal #OpenSource #NetworkPlanning #Fibre
