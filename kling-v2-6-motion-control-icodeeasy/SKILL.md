---
name: kling-v2-6-motion-control-icodeeasy
description: Transfer motion with Kling 2.6 Motion Control (kling-v2-6-motion-control) on iCodeEasy. Use for transferring motion from a reference video to a character image when this model is requested, or when invoking $kling-v2-6-motion-control-icodeeasy.
---

# Kling 2.6 Motion Control · iCodeEasy

固定使用 `kling-v2-6-motion-control`。同时安装 `icodeeasy-video-generations`，将 [kling_v2_6_motion_control.py](../icodeeasy-video-generations/scripts/kling_v2_6_motion_control.py) 解析为安装后的绝对路径，在用户项目目录执行。

将动作视频中的动作迁移到角色图片上。必填一张角色图片 `--reference-image` 和一段 MP4 动作视频 `--reference-video`，提示词可选。

- `--orientation image` 跟随图片中的角色朝向，视频长度须为 3–10 秒。默认使用此模式。
- `--orientation video` 跟随视频中的角色朝向，接受 3–30 秒的视频。
- `--mode` 可选 `std`（默认）或 `pro`。默认保留视频原声，用 `--no-keep-original-sound` 关闭。

输出时长由动作视频决定，不传分辨率、画幅、时长或生成音频参数。离线预检不读取远程素材，提交前核对视频格式和时长。

先离线预检。实际提交前把示例地址替换为可公开访问的 HTTPS 素材地址。用户授权付费生成后，创建输出目录并将 `--dry-run` 替换为 `--confirm-paid`。

```bash
python3 /absolute/path/to/icodeeasy-video-generations/scripts/kling_v2_6_motion_control.py --json run \
  --mode std --orientation image --prompt "保持角色外观，跟随参考视频里的舞步" \
  --reference-image https://example.com/dancer.png --reference-video https://example.com/steps.mp4 \
  --dry-run --output ./out/dance.mp4
```

从 `ICODEEASY_API_KEY` 读取凭据。保留任务 ID 和幂等键，提交结果不明时沿用同一请求和原幂等键。已有任务用 [video_task.py](../icodeeasy-video-generations/scripts/video_task.py) 的 `poll TASK_ID --wait` 或 `download TASK_ID --output PATH` 恢复。交付实际型号和本地视频绝对路径。详见 [认证和任务恢复](../icodeeasy-video-generations/references/api.md)。

[查看价格](https://icodeeasy.ai/models/kling-v2-6-motion-control/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [在线试用](https://icodeeasy.ai/models/kling-v2-6-motion-control/?utm_source=icodeeasy_skills&utm_medium=owned#playground) · [API 参数](https://icodeeasy.ai/docs/model-kling-v2-6-motion-control/?utm_source=icodeeasy_skills&utm_medium=owned)
