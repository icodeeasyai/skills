---
name: kling-v3-icodeeasy
description: Generate video with Kling V3 (kling-v3) on iCodeEasy. Use for text or opening and closing frames with optional synchronized audio when this model is requested, or when invoking $kling-v3-icodeeasy.
---

# Kling V3 · iCodeEasy

固定使用 `kling-v3`。同时安装 `icodeeasy-video-generations`，将 [kling_v3.py](../icodeeasy-video-generations/scripts/kling_v3.py) 解析为安装后的绝对路径，在用户项目目录执行。

可用文字生成视频，或通过 `--first-frame HTTPS_URL` 指定首帧。若要控制结尾，在首帧基础上加 `--last-frame HTTPS_URL`。默认生成同步音轨，可用 `--no-generate-audio` 关闭。

分辨率可选 `720p`、`1080p`、`4K`，时长为 3–15 秒。画幅可选 `16:9`、`9:16`、`1:1`。默认 720p、9:16、5 秒。

先离线预检。用户授权付费生成后，创建输出目录并将 `--dry-run` 替换为 `--confirm-paid`。

```bash
python3 /absolute/path/to/icodeeasy-video-generations/scripts/kling_v3.py --json run \
  --prompt "百叶窗逐渐打开，阳光落在桌面，窗外传来鸟鸣" --resolution 1080p \
  --ratio 16:9 --duration 8 --generate-audio \
  --dry-run --output ./out/morning.mp4
```

从 `ICODEEASY_API_KEY` 读取凭据。保留任务 ID 和幂等键，提交结果不明时沿用同一请求和原幂等键。已有任务用 [video_task.py](../icodeeasy-video-generations/scripts/video_task.py) 的 `poll TASK_ID --wait` 或 `download TASK_ID --output PATH` 恢复。交付实际型号和本地视频绝对路径。详见 [认证和任务恢复](../icodeeasy-video-generations/references/api.md)。

[查看价格](https://icodeeasy.ai/models/kling-v3/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [在线试用](https://icodeeasy.ai/models/kling-v3/?utm_source=icodeeasy_skills&utm_medium=owned#playground) · [API 参数](https://icodeeasy.ai/docs/model-kling-v3/?utm_source=icodeeasy_skills&utm_medium=owned)
