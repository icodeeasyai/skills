---
name: eleven-multilingual-v2-icodeeasy
description: Use when the user requests ElevenLabs Multilingual v2 text-to-speech (eleven-multilingual-v2) on iCodeEasy or invokes $eleven-multilingual-v2-icodeeasy.
---

# ElevenLabs Multilingual v2 via iCodeEasy

Use the exact model `eleven-multilingual-v2` to read the user's text as MP3. The default voice is Rachel. Use `--voice` for a compatible voice name or Voice ID.

- Input accepts up to 10,000 Unicode characters per request. For longer text, divide the original into consecutive sections and preserve the voice across sections.
- Optional controls are `--stability`, `--similarity-boost`, and `--style` from 0 to 1, `--speed` from 0.7 to 1.2, `--language-code` with two lowercase ISO 639-1 letters, and `--apply-text-normalization auto|on|off`.

Use the actual absolute path to the [shared audio script](../elevenlabs-audio-icodeeasy/scripts/generate_audio.py), installed beside this Skill under the same skills directory.

```bash
python3 /absolute/path/to/elevenlabs-audio-icodeeasy/scripts/generate_audio.py \
  --model eleven-multilingual-v2 --text "Bienvenue dans la galerie sonore." --speed 0.9 --dry-run
```

After the user requests generation, replace `--dry-run` with `--confirm-paid`. The script reads `ICODEEASY_API_KEY` and saves the MP3 under `out/audio/` by default. Use `--output` for a new `.mp3` path. Return the saved path to the user. Check usage before resubmitting after a timeout or disconnect. [API reference](https://icodeeasy.ai/en/docs/eleven-multilingual-v2/?utm_source=icodeeasy_skills&utm_medium=owned)

[Pricing](https://icodeeasy.ai/en/models/eleven-multilingual-v2/?utm_source=icodeeasy_skills&utm_medium=owned#pricing)
