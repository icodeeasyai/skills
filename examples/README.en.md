# Rainy café

[中文](README.md) · [Back to Skills](../README.en.md)

Plan a still, a six-second shot, a rain loop and a separate 3D prop around a blue ceramic cup. This project runs the four request builders offline and prints JSON. It needs no credentials or third-party Python packages and produces no media files.

## Run the scene

Download the [full repository](https://github.com/icodeeasyai/skills/archive/refs/heads/main.tar.gz), extract it and run this command from the root containing `examples`. Use Python 3.10 or newer. Individual skill installations omit this project.

```bash
python3 examples/preview.py
```

Each field in the output contains a request body. Check these defaults before planning a render.

| Field | Skill | Expected settings |
| --- | --- | --- |
| `image` | [Image 2.6 Sunburst](../image26-sunburst-icodeeasy/SKILL.md) | One 1K PNG with `aspect_ratio` set to `16:9` |
| `video` | [Seedance 2.5 Flash](../seedance-2-5-flash-icodeeasy/SKILL.md) | Same `ratio` as the still, 480p, `duration` of 6 and built-in audio. Mix in the rain effect below when editing |
| `audio` | [ElevenLabs Sound Effects v3](../elevenlabs-sfx-v3-icodeeasy/SKILL.md) | `duration_seconds` matches the shot and `loop` is true |
| `mesh` | [Hunyuan 3D 3.6](../hunyuan-3d-3-6-icodeeasy/SKILL.md) | The prompt describes only the cup. Keep `texture: false`. The default `Normal` mode produces 4K textures |

## Geometry

```bash
python3 examples/preview.py geometry
python3 examples/preview.py geometry --flash
```

The first command uses Hunyuan 3D 3.6. The second keeps the same input and options and selects [Hunyuan 3D 3.6 Flash](../hunyuan-3d-3-6-flash-icodeeasy/SKILL.md). To preview a textured model from text with Flash, run `python3 examples/preview.py mesh --flash`. Use the [Flash API guide](https://icodeeasy.ai/en/docs/hy-3d-3-6-flash/?utm_source=icodeeasy_skills&utm_medium=owned) to quote `hy-3d-3.6-flash` separately.

To make an untextured mesh from a photo, set `options.generate_type` to `Geometry` and keep `texture: false`. This example uses one image and omits `prompt`. It sets `options.face_count` to 100,000. You can target any integer from 1,000 to 2,000,000 faces at no extra charge. The default is 2,000,000.

The preview never downloads an image. Replace the `example.com` placeholder with a public HTTPS URL for your own photo before quoting or submitting. For a local PNG or JPEG, remove `image_url` and pass `--image-file` to the shared 3D script for both steps. The [API guide](https://icodeeasy.ai/en/docs/hy-3d-3-6/?utm_source=icodeeasy_skills&utm_medium=owned) explains how to quote this request in `image` mode.

## Reframe for a vertical clip

```bash
python3 examples/preview.py --ratio 9:16 --seconds 8
python3 examples/preview.py mesh
```

The first command changes both frames to portrait and both durations to eight seconds. The second previews the prop alone. Edit `SUBJECT` in [preview.py](preview.py) to swap in a new prop. The still, clip and mesh share a text description, so their shapes may vary. To control the first frame, prepare your still and follow the video skill’s reference image instructions.

## Change only the image model

```bash
python3 examples/preview.py compare --ratio 1:1
python3 -m unittest discover -s tests -p test_examples.py
```

If you generate the images, check the cup handle and rainy window in both results. Compare `sunburst` with `flare`. The test removes `model` and compares every other field, including the prompt, size, count and format. The preview has no paid mode. Its execution time measures only local request assembly.

## Compare the same bilingual narration

```bash
python3 examples/speech.py
```

The script prints three request bodies in order for Eleven Multilingual v2, v3 and v4. Only `model` changes. All three use Rachel, the same English and Chinese text and MP3 output. The preview runs offline and produces no audio.

For an actual run, confirm the cost first and follow the individual skills. Listen to [three recordings of the same line](https://icodeeasy.ai/en/docs/model-comparison/?utm_source=icodeeasy_skills&utm_medium=owned). If you repeat the test, record the billed character count, time to download the complete MP3 and final charge for each model. For tasks requiring an idempotency key, use a new one per task and reuse the original key and body on retries. Keep API keys, task identifiers and private result links out of source control.
