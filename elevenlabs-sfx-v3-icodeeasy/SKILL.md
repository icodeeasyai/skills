---
name: elevenlabs-sfx-v3-icodeeasy
description: Use when the user requests environmental or action sound effects with ElevenLabs Sound Effects v3 (elevenlabs-sfx-v3) on iCodeEasy or invokes $elevenlabs-sfx-v3-icodeeasy.
---

# ElevenLabs Sound Effects v3 via iCodeEasy

Use the exact model `elevenlabs-sfx-v3` to make sound effects as MP3.

- Describe the sound in up to 450 Unicode characters. Set `--duration-seconds` to a whole number from 1 through 30.
- Add `--loop` for loopable audio. Set `--prompt-influence` from 0 to 1 to control adherence to the description. The default influence is 0.3.

Use the actual absolute path to the [shared audio script](../elevenlabs-audio-icodeeasy/scripts/generate_audio.py), installed beside this Skill under the same skills directory.

```bash
python3 /absolute/path/to/elevenlabs-audio-icodeeasy/scripts/generate_audio.py \
  --model elevenlabs-sfx-v3 --text "Soft rain on a wooden roof" --duration-seconds 5 --loop --dry-run
```

After the user requests generation, replace `--dry-run` with `--confirm-paid`. The script reads `ICODEEASY_API_KEY` and saves the MP3 under `out/audio/` by default. Use `--output` for a new `.mp3` path. Return the saved path to the user. Check usage before resubmitting after a timeout or disconnect. [API reference](https://icodeeasy.ai/en/docs/elevenlabs-sfx-v3/?utm_source=icodeeasy_skills&utm_medium=owned)

[Pricing](https://icodeeasy.ai/en/models/elevenlabs-sfx-v3/?utm_source=icodeeasy_skills&utm_medium=owned#pricing)
