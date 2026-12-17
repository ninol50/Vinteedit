# Vidéo « Monsieur Yzen » – méditation japonaise pour s'endormir

- `yzen-meditation.mp4` : vidéo finale 1080x1920 (35 s) avec voix + musique.
- `yzen-meditation-sans-voix.mp4` : même vidéo, musique seule (pour doubler avec ta voix / une voix IA).

Régénérer : `python3 build_audio.py build && node render.js full`
(nécessite ffmpeg, espeak-ng + mbrola-fr1/fr4, Playwright/Chromium).
Le texte des dialogues se modifie dans `build_audio.py` (LINES).
