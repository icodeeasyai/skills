# iCodeEasy Video API Reference

## Authentication and safety

Commands use `ICODEEASY_API_KEY`, falling back to `OPENAI_API_KEY` and `ANTHROPIC_AUTH_TOKEN`. A network `create` or `run` requires `--confirm-paid`; use `--dry-run` first if authorization is absent or the payload needs review. Never print, commit, or otherwise expose credentials.

The default API base is `https://api.icodeeasy.ai`. Use `--base-url` to switch to `https://jp.icodeeasy.ai`, `https://us.icodeeasy.ai`, `https://sg.icodeeasy.ai`, or `https://hk.icodeeasy.ai`. The existing legacy `.cc` API domains remain available. A custom base requires `--trust-custom-base-url`. The scripts accept public HTTPS reference media only.

## Select a model command

Run the selected script with `--help` for its exact model-specific flags, limits, defaults, and incompatible combinations.

| Public model | Command |
| --- | --- |
| FLUX 3 Video | `python3 scripts/flux_3_video.py` |
| Gemini Omni 1.1 Flash | `python3 scripts/gemini_omni_1_1_flash.py` |
| Gemini Omni 1.2 Flash | `python3 scripts/gemini_omni_1_2_flash.py` |
| Gemini Omni Flash Preview | `python3 scripts/gemini_omni_flash_preview.py` |
| Grok Imagine 1.5 Video | `python3 scripts/grok_imagine_1_5_video.py` |
| HappyWan Prime | `python3 scripts/happywan_prime.py` |
| HappyWan | `python3 scripts/happywan.py` |
| Kling 3.0 Turbo | `python3 scripts/kling_v3_0_turbo.py` |
| Kling 4 | `python3 scripts/kling_v4.py` |
| Kling 4.0 Flash | `python3 scripts/kling_v4_flash.py` |
| Kling 4.5 Preview | `python3 scripts/kling_v4_5_preview.py` |
| Kling V3 Motion Control | `python3 scripts/kling_v3_motion_control.py` |
| Kling V3 Omni | `python3 scripts/kling_v3_omni.py` |
| Kling V3 | `python3 scripts/kling_v3.py` |
| Kling Video O1 | `python3 scripts/kling_video_o1.py` |
| MiniMax H3 | `python3 scripts/minimax_h3.py` |
| PixVerse V7 | `python3 scripts/pixverse_v7.py` |
| Seedance 1.5 Pro | `python3 scripts/doubao_seedance_1_5_pro.py` |
| Seedance 2.0 Fast | `python3 scripts/doubao_seedance_2_0_fast.py` |
| Seedance 2.0 Mini | `python3 scripts/doubao_seedance_2_0_mini.py` |
| Seedance 2.0 | `python3 scripts/doubao_seedance_2_0.py` |
| Seedance 2.5 Flash | `python3 scripts/doubao_seedance_2_5_flash.py` |
| Seedance 2.5 | `python3 scripts/doubao_seedance_2_5.py` |
| Seedance 2.6 | `python3 scripts/doubao_seedance_2_6.py` |
| Seedance 2.6 Flash | `python3 scripts/doubao_seedance_2_6_flash.py` |
| Veo 3.1 Fast | `python3 scripts/veo3_1_fast.py` |
| Vidu Q3 Mix | `python3 scripts/viduq3_mix.py` |
| Vidu Q3 Pro | `python3 scripts/viduq3_pro.py` |
| Vidu Q3 Turbo | `python3 scripts/viduq3_turbo.py` |
| Vidu Q3 | `python3 scripts/viduq3.py` |
| Vidu Q4 Preview | `python3 scripts/viduq4_preview.py` |
| Wan 3.0 Video | `python3 scripts/wan3_0_video.py` |

All model commands offer `create` and `run`:

- `create` submits one paid task and returns its ID.
- `run` submits once, polls that same ID until terminal state, and supports `--output` to download the completed video.

All Seedance 2.x models include audio in the video and its price. Omit the audio flag for new tasks. The CLI still sends `generate_audio=false` for `--no-generate-audio` so a retry can reproduce the original request body. The flag has no effect on new output or pricing. Seedance 1.5 Pro still supports silent video.

Seedance 2.5 and 2.5 Flash support repeatable `--reference-video HTTPS_URL` and `--reference-image HTTPS_URL` in reference-video mode. Use `--first-frame` and optionally `--last-frame` in frame mode, with the ratio omitted or set to `adaptive`. MiniMax H3 accepts fixed ratios with frame inputs. See the [public video API guide](https://icodeeasy.ai/docs/video-generation/) for media limits.

Seedance 2.6 Flash accepts 480p, 720p (default), or 1080p and generates 4–30 seconds of video with audio. Use up to two reference images and five reference videos (2–30 seconds each, 30 seconds combined). Frame guidance uses `adaptive` and cannot be mixed with ordinary references. The service measures input video duration for validation and billing.

## Reference media

Read the chosen command's `run --help`. An argument marked `HTTPS_URL` needs a publicly reachable image or video. An argument marked `ASSET_ID` needs a file uploaded under the same account. In an offline example, replace any placeholder `vasset_...` value with the returned ID before submitting.

For asset inputs, upload only media the user has authorized you to send. Keep the `kind` field before the file. Use `kind=video` for a video.

```bash
curl --fail-with-body -sS https://api.icodeeasy.ai/v1/videos/assets \
  -H "Authorization: Bearer ${ICODEEASY_API_KEY:?Set your iCodeEasy API key}" \
  -F 'kind=image' -F 'file=@reference.png;type=image/png'
```

Use the response's `id` with the model command, for example `--first-frame vasset_...`. Keep it separate from the video task ID. See [upload parameters](https://icodeeasy.ai/en/docs/video-generation/#video-assets-upload) for size and format limits.

## Recover a task

Use the original task ID with the model-independent commands below. Kling 2.6 and Kling 2.6 Motion Control are retired. You can still poll and download existing tasks for both models.

```bash
mkdir -p ./out
python3 scripts/video_task.py poll TASK_ID --wait
python3 scripts/video_task.py download TASK_ID --output ./out/video.mp4
```

Use `python3 scripts/video_task.py delete TASK_ID` only when the user explicitly requests deletion.

Creation uses `POST /v1/videos/generations`. Existing tasks use `GET /v1/videos/tasks/{id}`, `GET /v1/videos/tasks/{id}/content`, and `DELETE /v1/videos/tasks/{id}`. The API's `status_url` and `content_url` identify those canonical paths. Keep the API base and the opaque task ID; do not derive polling URLs from the creation path.

Content retrieval may redirect twice: from the authenticated content endpoint to a signed relay file URL, then to stored media. The downloader follows up to two redirects, keeps authentication only within the API origin, and removes it permanently after a cross-origin redirect. HTTPS-to-HTTP redirects remain refused.

## Idempotency and retries

Every create request sends an `Idempotency-Key`. To recover from an uncertain submission, reuse the original key with `--idempotency-key KEY`; do not start a second task with a fresh key. The commands do not automatically retry POST requests, because an ambiguous create could otherwise duplicate a paid task. Polling and downloading an existing task are safe alternatives while resolving uncertainty.

## Results and failures

Use `--json` for machine-readable output. A task remains `queued` or `running` until it reaches `succeeded` or `failed`. `run` and `video_task.py poll --wait` accept `--interval` and `--max-wait`; use each command's `--help` for the full option set.

Check the API response before attributing a failure. In particular, `401` usually means credentials are missing or invalid, `402` indicates unavailable balance or quota, `429` indicates rate limiting, and `5xx` indicates a service-side failure. Failed requests are not assumed to be free unless the API response says so.

An unsuccessful CLI operation is distinct from an unsuccessful generation. JSON errors include `error.stage` (`submission`, `poll`, `download`, or `delete`) and HTTP status/error code when available. After an accepted create, they retain `task_id`, `idempotency_key`, the last confirmed task `status`, and a `recovery_action`:

- `poll`: the latest status could not be confirmed. A 404 or timeout does not prove generation failed. Re-query the same task ID; do not start another paid task.
- `download`: file retrieval failed. If `status` is `succeeded`, explicitly tell the user generation succeeded and retry only `video_task.py download TASK_ID --output ./out/video.mp4`.
- `reuse_idempotency_key`: submission is uncertain and no task ID was received. Retain the original key and request payload for recovery; do not submit with a fresh key.

The CLI still exits nonzero when the requested operation does not finish. Treat only a task's explicit `status: failed` as a confirmed generation failure. If file retrieval continues to fail, the API Key owner's [usage details](https://icodeeasy.ai/dashboard/logs/) provide a preview/download recovery entry for successful videos.
