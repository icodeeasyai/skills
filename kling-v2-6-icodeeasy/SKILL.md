---
name: kling-v2-6-icodeeasy
description: Generate video with Kling 2.6 (kling-v2-6) on iCodeEasy. Use for text, an opening frame, or a pair of frames when this model is requested, or when invoking $kling-v2-6-icodeeasy.
---

# Kling 2.6 · iCodeEasy

固定使用 `kling-v2-6`。同时安装 `icodeeasy-video-generations`，将 [kling_v2_6.py](../icodeeasy-video-generations/scripts/kling_v2_6.py) 解析为安装后的绝对路径，在用户项目目录执行。

传入文字，或用 `--first-frame HTTPS_URL` 指定首帧。使用 `--last-frame HTTPS_URL` 时需同时传入首帧，并选择 `--resolution 1080p`。

默认静音。生成音轨时同时使用 `--resolution 1080p --generate-audio`，并省略尾帧。支持 `720p`、`1080p`，时长为 5 或 10 秒。画幅可选 `16:9`、`9:16`、`1:1`。默认 720p、9:16、5 秒。

先离线预检。实际提交前把示例地址替换为可公开访问的 HTTPS 素材地址。用户授权付费生成后，创建输出目录并将 `--dry-run` 替换为 `--confirm-paid`。

```bash
python3 /absolute/path/to/icodeeasy-video-generations/scripts/kling_v2_6.py --json run \
  --prompt "白色帆船穿过拱桥，镜头缓慢跟随" --resolution 1080p \
  --first-frame https://example.com/sailboat.jpg --last-frame https://example.com/bridge.jpg \
  --dry-run --output ./out/sailboat.mp4
```

从 `ICODEEASY_API_KEY` 读取凭据。保留任务 ID 和幂等键，提交结果不明时沿用同一请求和原幂等键。已有任务用 [video_task.py](../icodeeasy-video-generations/scripts/video_task.py) 的 `poll TASK_ID --wait` 或 `download TASK_ID --output PATH` 恢复。交付实际型号和本地视频绝对路径。详见 [认证和任务恢复](../icodeeasy-video-generations/references/api.md)。

[查看价格](https://icodeeasy.ai/models/kling-v2-6/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [在线试用](https://icodeeasy.ai/models/kling-v2-6/?utm_source=icodeeasy_skills&utm_medium=owned#playground) · [API 参数](https://icodeeasy.ai/docs/model-kling-v2-6/?utm_source=icodeeasy_skills&utm_medium=owned)
