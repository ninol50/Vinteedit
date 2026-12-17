# Vidéo « Monsieur Yzen » – méditation japonaise pour s'endormir

- `yzen-meditation.mp4` : vidéo finale 1080x1920 (32 s) avec voix + musique, style dessin animé 2D.
- `yzen-meditation-sans-voix.mp4` : même vidéo, musique seule (pour doubler avec ta voix / une voix IA).

Régénérer : `python3 build_audio.py build && node render.js full`
(nécessite ffmpeg, `pip install piper-tts`, Playwright/Chromium, et les voix
fr_FR-siwis-medium + fr_FR-upmc-medium de huggingface.co/rhasspy/piper-voices
dans le dossier indiqué par `VOICES_DIR`).
Le texte des dialogues se modifie dans `build_audio.py` (LINES).
- `photo-profil-yzen.png` : photo de profil 1080x1080 (régénérer : `node profile.js`).
