# Épisode 1 : un backbone DWDM Dakar → Kidira, du tracé au GSNR

*Série « TERANGA-NET : jumeau numérique d'un backbone DWDM, de la planification à la supervision », épisode 1 sur 8, par **Ing. Kabir KA***

## Pourquoi ce projet

Dans un réseau optique, tout commence par une question simple : **est-ce que le signal arrive ?**
Avant d'acheter un seul transpondeur, l'ingénieur de planification calcule le rapport
signal sur bruit de chaque chemin. Ce calcul décide du débit possible (100G, 200G ou 400G),
du nombre de régénérateurs et de la capacité de restauration du réseau.

J'ai voulu refaire toute la chaîne, de la planification à la supervision, sur un réseau
fictif mais crédible, avec uniquement des outils open source. Point de départ :
**GNPy**, l'outil de qualité de transmission du Telecom Infra Project, utilisé par
plusieurs opérateurs pour valider leurs designs.

## Le réseau

Un backbone national fictif de 11 sites ROADM, avec un focus sur le corridor Dakar → Kidira,
à la frontière malienne, que suit le trafic vers Bamako.

- **11 sites ROADM** : Dakar, Thiès, Touba, Kaolack, Tambacounda, Kidira, Saint-Louis, Matam,
  Ziguinchor, Kolda, Kédougou.
- **Centre et Ferlo** : Thiès – Diourbel – Touba, Touba – Kaolack, Touba – Linguère – Ranérou – Matam.
- **Casamance** : Kaolack – Nioro du Rip – Bounkiling – Ziguinchor – Kolda – Vélingara – Tambacounda.
- **Antenne Kédougou** : Tambacounda – Dialakoto – Mako – Kédougou, sans route de secours.
- **Axe principal (sud)** : Dakar, Mbour, Fatick, Kaolack, Kaffrine, Koungheul,
  Tambacounda, Goudiry, Kidira. 690 km, 8 spans.
- **Route nord**, le long du fleuve : Thiès, Louga, Saint-Louis, Richard-Toll,
  Ndioum, Matam, Bakel, Kidira.
- **Fibre G.652** à 0,22 dB/km, 0,5 dB de connecteur à chaque extrémité de span.
- **Spans de 61 à 115 km**, avec un amplificateur en ligne (ILA) dans chaque ville étape.
  Deux sites d'amplification (Thilogne, Kanel) ont été ajoutés pour qu'aucun span ne
  dépasse 120 km.

L'objectif de conception : si l'axe sud est coupé, Dakar–Kidira doit pouvoir être
restauré par une autre route (Touba et le Ferlo, ou le fleuve).

## La méthode

1. Les sites et les spans sont décrits dans un fichier Python lisible (`topology/sites.py`).
2. Un script génère la topologie au format GNPy, dans les deux sens de transmission.
3. GNPy fait l'**auto-design** : choix des amplificateurs (booster, ILA, préampli),
   gains et puissances par span.
4. On propage un peigne de **62 canaux à 64 GBd sur une grille de 75 GHz** (bande C,
   0 dBm par canal) et on récupère, au récepteur, l'OSNR (bruit ASE des amplis) et le
   **GSNR**, qui ajoute le bruit des effets non linéaires de la fibre.

Le GSNR est la bonne métrique : c'est lui qui se compare au seuil du transpondeur.

## Les résultats

### Chaque liaison ROADM → ROADM

| Liaison | Longueur | Spans | GSNR (0,1 nm) |
|---|---|---|---|
| Dakar → Thiès | 72 km | 1 | 28,2 dB |
| Dakar → Kaolack | 222 km | 3 | 25,8 dB |
| Thiès → Saint-Louis | 176 km | 2 | 25,8 dB |
| Matam → Kidira | 227 km | 3 | 25,4 dB |
| Tambacounda → Kidira | 200 km | 2 | 24,5 dB |
| Kaolack → Tambacounda | 268 km | 3 | 24,2 dB |
| Saint-Louis → Matam | 389 km | 4 | 22,3 dB |
| Touba → Matam (Ferlo) | 315 km | 3 | 22,9 dB |
| Kaolack → Ziguinchor | 269 km | 3 | 23,8 dB |
| Kolda → Tambacounda | 217 km | 2 | 23,8 dB |

Les maillons faibles sont les longues liaisons à spans de plus de 100 km : Saint-Louis → Matam
le long du fleuve, et la traversée du Ferlo. Le tableau complet des 14 liaisons est dans
`results/ep01/oms_gsnr.csv`.

### Le service Dakar → Kidira

| Scénario | Route | Longueur | GSNR | Latence |
|---|---|---|---|---|
| Nominal | Dakar > Kaolack > Tambacounda > Kidira | 690 km | **20,2 dB** | 3,4 ms |
| Coupure Kaffrine–Koungheul | Dakar > Thiès > Touba > Matam > Kidira | 756 km | **19,6 dB** | 3,7 ms |

La restauration par Touba et le Ferlo ajoute 66 km et un span, et ne coûte que **0,6 dB** de GSNR.
Les bruits s'additionnent en linéaire, span après span : un span de plus sur neuf ne fait pas
s'écrouler le GSNR. Le maillage national change donc la donne : sans Touba, la seule
alternative serait le fleuve (864 km, 19,1 dB).

## Ce que ça annonce pour la suite

Avec 2 dB de marge système :

- **100G** (seuil ~14 dB avec marge) : large marge, en nominal comme en secours.
- **200G** (~18 dB) : ça passe, avec 2,2 dB de marge en nominal et 1,6 dB en secours.
  C'est juste. Le vieillissement de la fibre pourrait l'effacer.
- **400G 16QAM** (~26 dB) : impossible de bout en bout. Seules les liaisons courtes
  (Dakar → Thiès) l'acceptent.

C'est tout le sujet de l'**épisode 2** : quel format choisir pour chaque demande, en
nominal et en secours ? Et de l'**épisode 3** : en optimisant la puissance par canal
(ici volontairement laissée à 0 dBm), combien de dB peut-on regagner ?

## Reproduire

```bash
git clone https://github.com/kabirmodou89-source/dwdm-digital-twin.git
cd dwdm-digital-twin
./setup_kali.sh
./run_ep01.sh                          # coupure par défaut : Kaffrine-Koungheul
./run_ep01.sh --cut Goudiry-Kidira     # testez une autre coupure
```

## Limites

Réseau et longueurs fictifs. Amplificateurs et transpondeurs génériques de la bibliothèque
GNPy. Pas de vieillissement ni de marge de fin de vie (épisode 3). Les ROADM sont modélisés
avec les pertes et l'OSNR par défaut de GNPy.
