# Post LinkedIn : épisode 2

**Visuel** : `results/ep02/fig2_lambdas_strategies.png` (ou une vidéo de l'écran NOC) ;
`fig1_gsnr_nominal_secours.png` en commentaire.

---

100G, 200G ou 400G ? La bonne réponse se décide… le jour de la coupure. ✂️

📍 TERANGA-NET, épisode 2 : choisir le format de chaque longueur d'onde sur mon backbone DWDM fictif du Sénégal.

9 demandes, 2,2 Tb/s, de Dakar à Kidira, Ziguinchor, Saint-Louis, Kédougou.
Pour chacune, j'ai calculé avec GNPy le GSNR de la route nominale ET de la route de secours disjointe.

Ce que montrent les calculs :
❌ Le 400G 16QAM ne passe nulle part de bout en bout (25,3 dB au mieux, seuil 26 dB)
⚠️ Deux services protégés 1+1 (Dakar → Ziguinchor et Dakar → Saint-Louis) ont un secours à 17,8 dB : le 200G (seuil 18 dB) ne tient pas, pour 0,2 dB
✅ En choisissant des formats qui passent aussi en secours, tout le trafic survit à une coupure

Le prix : 15 longueurs d'onde au lieu de 12. +25 %, 6 transpondeurs de plus.
C'est le vrai coût de la protection, et il se voit dès la planification, pas en exploitation.

👉 Épisode 3 : puissance optimale, vieillissement de la fibre et marges de fin de vie. Peut-on regagner ces 0,2 dB ?

Code open source : lien en commentaire.

Et vous : en planification, vous dimensionnez le format sur le nominal ou sur le pire cas de secours ?

#TERANGANET #DWDM #Optique #Télécoms #GNPy #Sénégal #OpenSource #NetworkPlanning #Fibre
