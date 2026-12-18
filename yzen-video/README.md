# Série « Maître Yzen » – méditation japonaise pour s'endormir

- `videos/yzen-<épisode>.mp4` : vidéos 1080x1920 prêtes à poster (voix + musique).
- `videos/sans-voix/` : mêmes vidéos, musique seule.
- `videos/LEGENDES.md` : légende + hashtags pour chaque vidéo.
- `episodes/*.json` : dialogues de chaque épisode (accroche, répliques, émotions).
- `photo-profil-yzen.png` : photo de profil 1080x1080 (`node profile.js`).

Nouvel épisode : copier un fichier de `episodes/`, changer les textes, puis
`VOICES_DIR=/chemin/voix ./make_all.sh episodes/mon-episode.json`.

Prérequis : ffmpeg, `pip install piper-tts`, Playwright/Chromium, et les voix
fr_FR-siwis-medium + fr_FR-upmc-medium (huggingface.co/rhasspy/piper-voices)
dans le dossier `VOICES_DIR`.
