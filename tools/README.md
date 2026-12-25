# Générateur du profil

Le `README.md` du profil et les images de `../assets/` sont générés par `build.py`, dans la
direction visuelle du portfolio : fond blanc, encre noire, un seul accent orange, Geist et
Geist Mono. Le texte des SVG est vectorisé (mis en forme avec HarfBuzz) pour s'afficher à
l'identique partout sur GitHub.

Chaque visuel existe en quatre variantes, choisies par la balise `<picture>` du README :

| Fichier | Affiché |
|---|---|
| `nom.svg` | bureau, thème clair |
| `nom-dark.svg` | bureau, thème sombre |
| `nom-m.svg` | mobile (≤ 600 px), thème clair |
| `nom-m-dark.svg` | mobile, thème sombre |

Pour modifier un contenu (projet, parcours, compétences…), éditez les constantes de `build.py`
(`CASES`, `PILLARS`, `WORKS`, `LABO`, `EXPERIENCE`, `FORMATION`, `STACK`, `HEADERS`), puis :

```bash
pip install -r requirements.txt
cd tools
python build.py    # réécrit ../assets/*.svg et ../README.md
```

Ne modifiez pas `README.md` à la main : il est réécrit à chaque génération.

Les polices (Geist et Geist Mono, licence OFL) sont téléchargées depuis le portfolio au premier
lancement, puis figées en graisses statiques dans `tools/fonts/`.
