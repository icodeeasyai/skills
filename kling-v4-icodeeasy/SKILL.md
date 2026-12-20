---
name: kling-v4-icodeeasy
description: Generate videos with Kling 4 (kling-v4) on iCodeEasy using text, frames, visual references, editing, or extension. Use when this model is requested or invoking $kling-v4-icodeeasy.
---

# Kling 4 · iCodeEasy

固定使用 `kling-v4`。同时安装 `icodeeasy-video-generations`，将 [kling_v4.py](../icodeeasy-video-generations/scripts/kling_v4.py) 解析为安装后的绝对路径，从用户项目目录执行。

默认 720p、5 秒，支持 1080p 和 3–30 秒整数时长。音轨始终开启。文生画幅默认 `16:9`，还可选 `9:16`、`1:1`、`21:9`。

- 帧引导用 `--first-frame`，可再加 `--last-frame`。有首帧时可省略提示词。
- 参考生成用 `--reference-image` 和 `--reference-video`，分别最多 8 张图和 5 段视频。每段 3–30 秒，合计不超过 30 秒。可用 `--ratio auto`。参考图与首尾帧分开使用。
- 编辑用 `--mode edit` 和一个 `--reference-video`，可另加参考图。省略 `--duration` 时跟随原片时长，向上取整。
- 续写用 `--mode extend` 和一个 `--reference-video`，只可附加一张目标尾帧 `--last-frame`，省略 `--ratio`。

传入参考素材时先向 `POST /v1/videos/assets` 上传同账号素材。multipart 中先发 `kind=image` 或 `kind=video`，再发 `file`。将返回的 `id` 传给素材选项，不能直接传公网 URL。示例中的 `vasset_*` 需替换成实际素材 ID。

先离线预检。获得付费生成授权后，创建输出目录并将 `--dry-run` 替换为 `--confirm-paid`。

```bash
python3 /absolute/path/to/icodeeasy-video-generations/scripts/kling_v4.py --json run \
  --prompt "镜头继续前进，远处的灯塔逐渐清晰" --mode extend --duration 6 \
  --reference-video vasset_clip --last-frame vasset_lighthouse \
  --dry-run --output ./out/lighthouse.mp4
```

从 `ICODEEASY_API_KEY` 读取凭据。保留任务 ID 和幂等键，提交结果不明时沿用同一请求和原幂等键。已有任务用 [video_task.py](../icodeeasy-video-generations/scripts/video_task.py) 的 `poll TASK_ID --wait` 或 `download TASK_ID --output PATH` 恢复。交付实际型号和本地视频绝对路径。详见 [认证和任务恢复](../icodeeasy-video-generations/references/api.md)。

[查看价格](https://icodeeasy.ai/models/kling-v4/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [在线试用](https://icodeeasy.ai/models/kling-v4/?utm_source=icodeeasy_skills&utm_medium=owned#playground) · [API 参数](https://icodeeasy.ai/docs/model-kling-v4/?utm_source=icodeeasy_skills&utm_medium=owned)
