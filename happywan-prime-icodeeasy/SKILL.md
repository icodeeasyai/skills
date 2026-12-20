---
name: happywan-prime-icodeeasy
description: Use when generating HappyWan Prime videos (happywan-prime) on iCodeEasy including 4K HDR, first or last frames, and uploaded reference images, or when invoking $happywan-prime-icodeeasy.
---

# HappyWan Prime · iCodeEasy

此入口固定使用 `happywan-prime`。同时安装 `icodeeasy-video-generations`，将 [happywan_prime.py](../icodeeasy-video-generations/scripts/happywan_prime.py) 解析为实际绝对路径，从用户项目目录运行。认证、幂等键和恢复方式见 [共享视频 API 说明](../icodeeasy-video-generations/references/api.md)。

默认 1080p、`adaptive`、5 秒并生成音轨，可用 `--no-generate-audio` 关闭。`--resolution` 可选 `480p`、`720p`、`1080p`、`4k`、`4k-hdr`。需要 4K HDR 时直接选择 `4k-hdr`。`--duration` 为 2–45 的整数秒。画幅可选 `adaptive`、`21:9`、`16:9`、`4:3`、`1:1`、`3:4`、`9:16`。

纯文字模式需要提示词。有图片时可以省略提示词。提示词最多 20,000 个字符。`--first-frame` 和 `--last-frame` 可单独使用或成对使用。也可重复传入 `--reference-image`，最多 50 张，不能与帧混用。

图片参数填写同一账户上传后返回的 `vasset_…` 素材 ID。上传时向 `POST /v1/videos/assets` 发送 multipart 表单，先放 `kind=image`，再放 `file`，取 HTTP 201 响应中的 `id`。不要在生成请求中直接传图片 URL、音频或视频素材。

先离线预检。用户已授权付费生成时，创建输出目录，用 `--confirm-paid` 替换 `--dry-run`。

```bash
python3 /absolute/path/to/icodeeasy-video-generations/scripts/happywan_prime.py --json run \
  --prompt "金色日光穿过玻璃天窗，光斑掠过深蓝色池水" --resolution 4k-hdr --ratio 21:9 --duration 5 \
  --dry-run --output ./out/happywan-prime.mp4
```

保留幂等键和任务 ID。提交结果不明时，使用相同请求和原幂等键恢复。已有任务时，用 [video_task.py](../icodeeasy-video-generations/scripts/video_task.py) 的 `poll TASK_ID --wait` 或 `download TASK_ID --output PATH` 继续。完成后交付型号和视频文件绝对路径。

[查看价格](https://icodeeasy.ai/models/happywan-prime/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [在线试用](https://icodeeasy.ai/models/happywan-prime/?utm_source=icodeeasy_skills&utm_medium=owned#playground) · [API 参数](https://icodeeasy.ai/docs/model-happywan-prime/?utm_source=icodeeasy_skills&utm_medium=owned)
