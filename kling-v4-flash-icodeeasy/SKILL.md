---
name: kling-v4-flash-icodeeasy
description: Generate videos with Kling 4.0 Flash (kling-v4-flash) on iCodeEasy using 720p text-to-video, single-frame guidance, references, editing, or extension. Use when this model is requested or invoking $kling-v4-flash-icodeeasy.
---

# Kling 4.0 Flash · iCodeEasy

固定使用 `kling-v4-flash`。同时安装 `icodeeasy-video-generations`，将 [kling_v4_flash.py](../icodeeasy-video-generations/scripts/kling_v4_flash.py) 解析为安装后的绝对路径，从用户项目目录执行。

仅支持 720p、3–20 秒，默认 5 秒，始终生成音轨。文生默认画幅 `16:9`，还可选 `9:16`、`1:1`、`21:9`。

- 图生视频只传一张 `--first-frame`，画幅跟随首帧，省略 `--ratio`。此时提示词可省略。
- 参考生成可重复传入 `--reference-image` 和 `--reference-video`，最多 10 张图、5 段视频，视频每段 3–20 秒且合计不超过 20 秒。可选 `--ratio auto`。普通参考图与首帧分开使用。
- 编辑用 `--mode edit` 和一个 3–20 秒的 `--reference-video`，可另加参考图。省略 `--duration` 时跟随原片时长。
- 续写用 `--mode extend` 和一个 `--reference-video`，省略图片和 `--ratio`，只返回新增片段。

传入参考素材时先向 `POST /v1/videos/assets` 上传同账号素材。multipart 中先发 `kind=image` 或 `kind=video`，再发 `file`。将返回的 `id` 传给素材选项，不能直接传公网 URL。示例中的 `vasset_*` 需替换成实际素材 ID。

先离线预检。获得付费生成授权后，创建输出目录并将 `--dry-run` 替换为 `--confirm-paid`。

```bash
python3 /absolute/path/to/icodeeasy-video-generations/scripts/kling_v4_flash.py --json run \
  --prompt "将街道改成雨后夜景，保留原片中的人物与动作" \
  --mode edit --reference-video vasset_street \
  --dry-run --output ./out/street.mp4
```

从 `ICODEEASY_API_KEY` 读取凭据。保留任务 ID 和幂等键，提交结果不明时沿用同一请求和原幂等键。已有任务用 [video_task.py](../icodeeasy-video-generations/scripts/video_task.py) 的 `poll TASK_ID --wait` 或 `download TASK_ID --output PATH` 恢复。交付实际型号和本地视频绝对路径。详见 [认证和任务恢复](../icodeeasy-video-generations/references/api.md)。

[查看价格](https://icodeeasy.ai/models/kling-v4-flash/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [在线试用](https://icodeeasy.ai/models/kling-v4-flash/?utm_source=icodeeasy_skills&utm_medium=owned#playground) · [API 参数](https://icodeeasy.ai/docs/model-kling-v4-flash/?utm_source=icodeeasy_skills&utm_medium=owned)
