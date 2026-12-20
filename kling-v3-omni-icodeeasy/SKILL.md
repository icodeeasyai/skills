---
name: kling-v3-omni-icodeeasy
description: Generate video with Kling V3 Omni (kling-v3-omni) on iCodeEasy. Use for text, frame guidance, or up to two unordered reference images when this model is requested, or when invoking $kling-v3-omni-icodeeasy.
---

# Kling V3 Omni · iCodeEasy

固定使用 `kling-v3-omni`。同时安装 `icodeeasy-video-generations`，将 [kling_v3_omni.py](../icodeeasy-video-generations/scripts/kling_v3_omni.py) 解析为安装后的绝对路径，在用户项目目录执行。

可用文字生成视频。需要参考图时，按用途选择一种输入方式。

- 控制开场和收尾时用 `--first-frame HTTPS_URL`，可再加 `--last-frame HTTPS_URL`。
- 只参考主体或场景时，传入一到两次 `--reference-image HTTPS_URL`。普通参考图不能与首尾帧混用。

默认生成同步音轨，使用 `--no-generate-audio` 可关闭。分辨率可选 `720p`、`1080p`、`4K`，时长为 3–15 秒。画幅可选 `16:9`、`9:16`、`1:1`。默认 720p、9:16、5 秒。

先离线预检。实际提交前把示例地址替换为可公开访问的 HTTPS 素材地址。用户授权付费生成后，创建输出目录并将 `--dry-run` 替换为 `--confirm-paid`。

```bash
python3 /absolute/path/to/icodeeasy-video-generations/scripts/kling_v3_omni.py --json run \
  --prompt "红色自行车滑过海边公路，镜头平稳侧移" --no-generate-audio \
  --reference-image https://example.com/bicycle.jpg --reference-image https://example.com/coast.jpg \
  --dry-run --output ./out/bicycle.mp4
```

从 `ICODEEASY_API_KEY` 读取凭据。保留任务 ID 和幂等键，提交结果不明时沿用同一请求和原幂等键。已有任务用 [video_task.py](../icodeeasy-video-generations/scripts/video_task.py) 的 `poll TASK_ID --wait` 或 `download TASK_ID --output PATH` 恢复。交付实际型号和本地视频绝对路径。详见 [认证和任务恢复](../icodeeasy-video-generations/references/api.md)。

[查看价格](https://icodeeasy.ai/models/kling-v3-omni/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [在线试用](https://icodeeasy.ai/models/kling-v3-omni/?utm_source=icodeeasy_skills&utm_medium=owned#playground) · [API 参数](https://icodeeasy.ai/docs/model-kling-v3-omni/?utm_source=icodeeasy_skills&utm_medium=owned)
