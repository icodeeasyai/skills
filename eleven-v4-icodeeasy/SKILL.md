---
name: eleven-v4-icodeeasy
description: Use when the user requests ElevenLabs Eleven v4 text-to-speech (eleven-v4) on iCodeEasy or invokes $eleven-v4-icodeeasy.
---

# ElevenLabs Eleven v4 via iCodeEasy

Use the exact model `eleven-v4` to read the user's text as MP3. The default voice is Rachel. Use `--voice` for a compatible voice name or Voice ID.

- Input accepts up to 5,000 Unicode characters per request. For longer text, divide the original into consecutive sections and preserve the voice across sections.
- Optional controls are `--stability` and `--similarity-boost` from 0 to 1, `--seed` from 0 to 4294967295, `--language-code` with two lowercase ISO 639-1 letters, and `--apply-text-normalization auto|on|off`.

Use the actual absolute path to the [shared audio script](../elevenlabs-audio-icodeeasy/scripts/generate_audio.py), installed beside this Skill under the same skills directory.

```bash
python3 /absolute/path/to/elevenlabs-audio-icodeeasy/scripts/generate_audio.py \
  --model eleven-v4 --text "Welcome to the audio gallery." --similarity-boost 0.8 --dry-run
```

After the user requests generation, replace `--dry-run` with `--confirm-paid`. The script reads `ICODEEASY_API_KEY` and saves the MP3 under `out/audio/` by default. Use `--output` for a new `.mp3` path. Return the saved path to the user. Check usage before resubmitting after a timeout or disconnect. [API reference](https://icodeeasy.ai/en/docs/eleven-v4/?utm_source=icodeeasy_skills&utm_medium=owned)

[Pricing](https://icodeeasy.ai/en/models/eleven-v4/?utm_source=icodeeasy_skills&utm_medium=owned#pricing)
