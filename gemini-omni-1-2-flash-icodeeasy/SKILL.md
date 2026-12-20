---
name: gemini-omni-1-2-flash-icodeeasy
description: Generate Gemini Omni 1.2 Flash videos (gemini-omni-1.2-flash) on iCodeEasy from text, frames, or reference images, or edit or extend a video. Use when Gemini Omni 1.2 Flash is requested or invoking $gemini-omni-1-2-flash-icodeeasy.
---

# Gemini Omni 1.2 Flash · iCodeEasy

固定使用 `gemini-omni-1.2-flash`。同时安装 `icodeeasy-video-generations`，将 [gemini_omni_1_2_flash.py](../icodeeasy-video-generations/scripts/gemini_omni_1_2_flash.py) 解析为安装后的绝对路径，从用户项目目录运行。

分辨率可选 `360p`、`720p`、`1080p`、`4k`，默认 720p。每种模式都需要提示词。

- 用文字或一张 `--first-frame` 生成 3–15 秒视频，默认 10 秒。可加 `--last-frame`，两帧间插值时限制为 3–10 秒。
- 参考图模式每张传一次 `--reference-image`，最多 10 张，与首尾帧分开使用。
- 编辑用 `--reference-video`，提交一段最多 15 秒、64 MB 的 MP4 或 MOV。此时省略 `--duration`，按源视频时长计费。
- 续写时加 `--generation-mode extend`，再选一段上述视频或用 `--source-task-id` 指定本人已完成的同型号 API 任务（使用创建响应中的任务 ID）。用 `--duration` 设定新增的 3–10 秒，按新增时长计费。编辑和续写都不搭配图片。

画幅可选 `16:9`（默认）或 `9:16`。视频自带音轨，省略音轨开关。素材需先用同一账户上传到 `POST /v1/videos/assets`，multipart 先传 `kind=image` 或 `kind=video`，再传 `file`。图片或视频参数使用返回的 `id`，形如 `vasset_…`。

```bash
python3 /absolute/path/to/icodeeasy-video-generations/scripts/gemini_omni_1_2_flash.py --json run \
  --prompt "一只蓝色纸船缓缓漂向木桥，镜头沿水面向前推进" --duration 12 --resolution 1080p \
  --dry-run --output ./out/gemini-omni-1-2-flash.mp4
```

先离线预检。获得付费生成授权后，创建输出目录，将 `--dry-run` 换成 `--confirm-paid`。保存任务 ID 与幂等键。提交状态不明时使用原请求和原幂等键。已获得任务 ID 时，用 [video_task.py](../icodeeasy-video-generations/scripts/video_task.py) 的 `poll TASK_ID --wait` 或 `download TASK_ID --output PATH` 恢复原任务。交付实际型号和本地文件绝对路径。详见[认证和任务恢复](../icodeeasy-video-generations/references/api.md)。

[查看价格](https://icodeeasy.ai/models/gemini-omni-1-2-flash/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [在线试用](https://icodeeasy.ai/models/gemini-omni-1-2-flash/?utm_source=icodeeasy_skills&utm_medium=owned#playground) · [API 参数](https://icodeeasy.ai/docs/model-gemini-omni-1-2-flash/?utm_source=icodeeasy_skills&utm_medium=owned)
