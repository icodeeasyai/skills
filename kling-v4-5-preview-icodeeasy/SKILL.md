---
name: kling-v4-5-preview-icodeeasy
description: Generate videos with Kling 4.5 Preview (kling-v4.5-preview) on iCodeEasy using text or first and last frame guidance. Use when this model is requested or invoking $kling-v4-5-preview-icodeeasy.
---

# Kling 4.5 Preview · iCodeEasy

固定使用 `kling-v4.5-preview`。同时安装 `icodeeasy-video-generations`，将 [kling_v4_5_preview.py](../icodeeasy-video-generations/scripts/kling_v4_5_preview.py) 解析为安装后的绝对路径，从用户项目目录执行。

每次提供提示词。默认 1080p、5 秒，支持 480p、1080p 和 3–45 秒，音轨始终开启。

文生视频默认画幅 `16:9`，也可选 `9:16`、`1:1`、`21:9`、`4:3`、`3:4`。图生视频传 `--first-frame`，可再加 `--last-frame`，省略 `--ratio` 以跟随首帧。此型号不接受普通参考图、参考视频、编辑或续写。

传入参考素材时先向 `POST /v1/videos/assets` 上传同账号素材。multipart 中先发 `kind=image` 或 `kind=video`，再发 `file`。将返回的 `id` 传给素材选项，不能直接传公网 URL。

先离线预检。获得付费生成授权后，创建输出目录并将 `--dry-run` 替换为 `--confirm-paid`。

```bash
python3 /absolute/path/to/icodeeasy-video-generations/scripts/kling_v4_5_preview.py --json run \
  --prompt "蓝色纸船随水流穿过桥洞，镜头缓慢跟随" \
  --resolution 1080p --duration 8 --ratio 16:9 \
  --dry-run --output ./out/paper-boat.mp4
```

从 `ICODEEASY_API_KEY` 读取凭据。保留任务 ID 和幂等键，提交结果不明时沿用同一请求和原幂等键。已有任务用 [video_task.py](../icodeeasy-video-generations/scripts/video_task.py) 的 `poll TASK_ID --wait` 或 `download TASK_ID --output PATH` 恢复。交付实际型号和本地视频绝对路径。详见 [认证和任务恢复](../icodeeasy-video-generations/references/api.md)。

[查看价格](https://icodeeasy.ai/models/kling-v4-5-preview/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [在线试用](https://icodeeasy.ai/models/kling-v4-5-preview/?utm_source=icodeeasy_skills&utm_medium=owned#playground) · [API 参数](https://icodeeasy.ai/docs/model-kling-v4-5-preview/?utm_source=icodeeasy_skills&utm_medium=owned)
