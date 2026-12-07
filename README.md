# Samouraï Vagabond

Action-RPG mobile en pixel art (vue de dessus), inspiré des RPG mobiles des années 2010. Fait avec **Unity 6**.

![Aperçu](docs/apercus/zenonia_style.gif)

## Lancer la démo
1. Clone ce dépôt.
2. Dans **Unity Hub** → **Add** → **Add project from disk** → choisis le dossier du dépôt (Unity 6).
3. À l'ouverture, menu **Samurai → Construire la démo**, puis **Play**.

| Action | Clavier | Tactile |
|---|---|---|
| Se déplacer | ZQSD / flèches | Joystick |
| Attaquer | J / Espace | ATTAQUE |
| Tourbillon | K | TOURBILLON |
| Katana suivant | T | KATANA |

## Structure
- `Assets/Samurai/Scripts` : gameplay (joueur, slimes, dégâts, caméra, UI tactile)
- `Assets/Samurai/Editor` : import pixel art automatique et construction de la scène
- `Assets/Samurai/Resources/Samurai` : sprites (5 niveaux de katana × 4 directions), effets, carte
- `tools/blender` : pipeline Blender → pixel art qui génère les sprites
- `docs/apercus` : GIF de test
