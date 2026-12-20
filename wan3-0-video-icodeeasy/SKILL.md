---
name: wan3-0-video-icodeeasy
description: Use when generating Wan 3.0 Video videos (wan3.0-video) on iCodeEasy from text or a public first-frame URL, or when invoking $wan3-0-video-icodeeasy.
---

# Wan 3.0 Video · iCodeEasy

此入口固定使用 `wan3.0-video`。同时安装 `icodeeasy-video-generations`，将 [wan3_0_video.py](../icodeeasy-video-generations/scripts/wan3_0_video.py) 解析为实际绝对路径，从用户项目目录运行。认证、幂等键和恢复方式见 [共享视频 API 说明](../icodeeasy-video-generations/references/api.md)。

文字提示词必填。可用 `--first-frame HTTPS_URL` 加一张公网可访问的首帧图片。没有尾帧、视频输入或音轨开关。

默认生成 2 秒、480p、16:9 的视频。`--duration` 支持 2–30 的整数秒，`--resolution` 支持 `480p`、`720p`、`1080p`。各档均支持 `16:9` 和 `9:16`，`1:1` 仅适用于 480p。

先离线预检。用户已授权付费生成时，创建输出目录，用 `--confirm-paid` 替换 `--dry-run`。

```bash
python3 /absolute/path/to/icodeeasy-video-generations/scripts/wan3_0_video.py --json run \
  --prompt "晨雾散开，镜头沿山脊缓缓推进" --resolution 480p --ratio 1:1 --duration 3 \
  --dry-run --output ./out/wan3-0-video.mp4
```

保留幂等键和任务 ID。提交结果不明时，使用相同请求和原幂等键恢复。已有任务时，用 [video_task.py](../icodeeasy-video-generations/scripts/video_task.py) 的 `poll TASK_ID --wait` 或 `download TASK_ID --output PATH` 继续。完成后交付型号和视频文件绝对路径。

[查看价格](https://icodeeasy.ai/models/wan3-0-video/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [在线试用](https://icodeeasy.ai/models/wan3-0-video/?utm_source=icodeeasy_skills&utm_medium=owned#playground) · [API 参数](https://icodeeasy.ai/docs/model-wan3-0-video/?utm_source=icodeeasy_skills&utm_medium=owned)
