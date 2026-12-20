---
name: elevenlabs-audio-icodeeasy
description: Use when the user requests ElevenLabs audio generation on iCodeEasy with Eleven v3, Eleven v4, Eleven Multilingual v2, or Sound Effects v3.
---

# ElevenLabs Audio via iCodeEasy

Use the [audio script](scripts/generate_audio.py) with Python 3 and the exact model requested.

| Model | Request | Limit |
| --- | --- | --- |
| `eleven-v3` | Text to speech | 5,000 Unicode characters |
| `eleven-v4` | Text to speech | 5,000 Unicode characters |
| `eleven-multilingual-v2` | Text to speech | 10,000 Unicode characters |
| `elevenlabs-sfx-v3` | Text to sound effect | 450 Unicode characters and 1–30 whole seconds |

Run the script from the user's project directory using its actual absolute path. Use `--text` for a short request or `--text-file` with a UTF-8 source file. Use `--dry-run` to inspect the request locally. After the user requests a generation, use `--confirm-paid` in place of `--dry-run` to make one billable request. The script reads the iCodeEasy account key from `ICODEEASY_API_KEY`. If needed, use `--host` to select `jp.icodeeasy.ai`, `us.icodeeasy.ai`, `sg.icodeeasy.ai` or `hk.icodeeasy.ai`.

The script saves the MP3 under `out/audio/` by default. Use `--output` to select a new `.mp3` path. Return the selected model and saved path. For a timeout or disconnect, check usage before resubmitting. Use the `X-Request-Id` for troubleshooting when available. [Usage history](https://icodeeasy.ai/dashboard/logs/)

[Speech models and voices](https://icodeeasy.ai/en/docs/speech-generation/?utm_source=icodeeasy_skills&utm_medium=owned) · [Sound effects API](https://icodeeasy.ai/en/docs/elevenlabs-sfx-v3/?utm_source=icodeeasy_skills&utm_medium=owned) · [Audio rates](https://icodeeasy.ai/en/pricing/?utm_source=icodeeasy_skills&utm_medium=owned)
