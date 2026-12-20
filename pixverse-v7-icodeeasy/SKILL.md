---
name: pixverse-v7-icodeeasy
description: Use when generating PixVerse V7 videos (pixverse-v7) on iCodeEasy from text, a first frame, or uploaded reference images, or when invoking $pixverse-v7-icodeeasy.
---

# PixVerse V7 · iCodeEasy

此入口固定使用 `pixverse-v7`。同时安装 `icodeeasy-video-generations`，将 [pixverse_v7.py](../icodeeasy-video-generations/scripts/pixverse_v7.py) 解析为实际绝对路径，从用户项目目录运行。认证、幂等键和恢复方式见 [共享视频 API 说明](../icodeeasy-video-generations/references/api.md)。

默认 720p、5 秒且不生成音轨。加 `--generate-audio` 开启音轨。`--resolution` 可选 `480p`、`720p`、`1080p`、`2k`。`--duration` 为 3–60 的整数秒。

- 文字生成需要提示词，默认 `16:9`。固定画幅可选 `16:9`、`4:3`、`3:2`、`21:9`、`1:1`、`9:16`、`3:4`、`2:3`。
- 首帧模式传一张 `--first-frame`，可省略提示词。省略 `--ratio` 以跟随首帧画幅。
- 参考图模式重复使用 `--reference-image`，最多 30 张，必须给出提示词。画幅默认 `auto`，也可选固定画幅。不能混用首帧和参考图。

图片参数填写同一账户上传后返回的 `vasset_…` 素材 ID。上传时向 `POST /v1/videos/assets` 发送 multipart 表单，先放 `kind=image`，再放 `file`，取 HTTP 201 响应中的 `id`。不要在生成请求中直接传图片 URL、音频或视频素材。

先离线预检。用户已授权付费生成时，创建输出目录，用 `--confirm-paid` 替换 `--dry-run`。

```bash
python3 /absolute/path/to/icodeeasy-video-generations/scripts/pixverse_v7.py --json run \
  --prompt "镜头从沙滩平移到海面，浪潮声逐渐清晰" --resolution 720p --duration 5 --generate-audio \
  --dry-run --output ./out/pixverse-v7.mp4
```

保留幂等键和任务 ID。提交结果不明时，使用相同请求和原幂等键恢复。已有任务时，用 [video_task.py](../icodeeasy-video-generations/scripts/video_task.py) 的 `poll TASK_ID --wait` 或 `download TASK_ID --output PATH` 继续。完成后交付型号和视频文件绝对路径。

[查看价格](https://icodeeasy.ai/models/pixverse-v7/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [在线试用](https://icodeeasy.ai/models/pixverse-v7/?utm_source=icodeeasy_skills&utm_medium=owned#playground) · [API 参数](https://icodeeasy.ai/docs/model-pixverse-v7/?utm_source=icodeeasy_skills&utm_medium=owned)
