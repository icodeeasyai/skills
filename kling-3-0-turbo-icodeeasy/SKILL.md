---
name: kling-3-0-turbo-icodeeasy
description: Generate video with Kling 3.0 Turbo (kling-3.0-turbo) on iCodeEasy. Use for text or a single opening frame when this model is requested, or when invoking $kling-3-0-turbo-icodeeasy.
---

# Kling 3.0 Turbo · iCodeEasy

固定使用 `kling-3.0-turbo`。同时安装 `icodeeasy-video-generations`，将 [kling_v3_0_turbo.py](../icodeeasy-video-generations/scripts/kling_v3_0_turbo.py) 解析为安装后的绝对路径，在用户项目目录执行。

可用文字生成视频，也可添加一张首帧图片 `--first-frame HTTPS_URL`，用提示词描述接下来的镜头或主体运动。仅支持首帧引导，不支持尾帧和生成音频。

分辨率可选 `720p`、`1080p`，时长为 3–15 秒。画幅可选 `16:9`、`9:16`、`1:1`。默认 720p、9:16、5 秒。

先离线预检。实际提交前把示例地址替换为可公开访问的 HTTPS 素材地址。用户授权付费生成后，创建输出目录并将 `--dry-run` 替换为 `--confirm-paid`。

```bash
python3 /absolute/path/to/icodeeasy-video-generations/scripts/kling_v3_0_turbo.py --json run \
  --prompt "镜头从车轮向上摇，露出车窗外的雪山" --duration 4 \
  --first-frame https://example.com/train.jpg \
  --dry-run --output ./out/train.mp4
```

从 `ICODEEASY_API_KEY` 读取凭据。保留任务 ID 和幂等键，提交结果不明时沿用同一请求和原幂等键。已有任务用 [video_task.py](../icodeeasy-video-generations/scripts/video_task.py) 的 `poll TASK_ID --wait` 或 `download TASK_ID --output PATH` 恢复。交付实际型号和本地视频绝对路径。详见 [认证和任务恢复](../icodeeasy-video-generations/references/api.md)。

[查看价格](https://icodeeasy.ai/models/kling-3-0-turbo/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [在线试用](https://icodeeasy.ai/models/kling-3-0-turbo/?utm_source=icodeeasy_skills&utm_medium=owned#playground) · [API 参数](https://icodeeasy.ai/docs/model-kling-3-0-turbo/?utm_source=icodeeasy_skills&utm_medium=owned)
