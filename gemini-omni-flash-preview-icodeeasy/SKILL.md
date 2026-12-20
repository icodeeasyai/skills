---
name: gemini-omni-flash-preview-icodeeasy
description: Generate Gemini Omni Flash Preview videos (gemini-omni-flash-preview) on iCodeEasy from text or references, or edit or extend a source video. Use when Gemini Omni Flash Preview is requested or invoking $gemini-omni-flash-preview-icodeeasy.
---

# Gemini Omni Flash Preview · iCodeEasy

固定使用 `gemini-omni-flash-preview`。同时安装 `icodeeasy-video-generations`，将 [gemini_omni_flash_preview.py](../icodeeasy-video-generations/scripts/gemini_omni_flash_preview.py) 解析为安装后的绝对路径，从用户项目目录运行。

固定输出 720p。用提示词描述 3–10 秒的镜头节奏，省略 `--duration`。可单独用文字，或用 `--reference-image` 传入最多 16 张普通参考图。此型号没有首尾帧控制。

编辑时用 `--reference-video` 提供一段 3–24 秒的视频，省略 `--ratio`。续写时加 `--generation-mode extend`，选择上述视频或用 `--source-task-id` 指定本人已完成并结算的同型号 API 任务（使用创建响应中的任务 ID）。素材和上下文可能另计，按任务实际用量结算。

画幅可选 `16:9`（默认）或 `9:16`。视频自带音轨，省略音轨开关。素材需先用同一账户上传到 `POST /v1/videos/assets`，multipart 先传 `kind=image` 或 `kind=video`，再传 `file`。图片或视频参数使用返回的 `id`，形如 `vasset_…`。

```bash
python3 /absolute/path/to/icodeeasy-video-generations/scripts/gemini_omni_flash_preview.py --json run \
  --prompt "六秒镜头，前三秒跟随萤火虫飞越池塘，后三秒停在荷叶上" --ratio 9:16 \
  --dry-run --output ./out/gemini-omni-flash-preview.mp4
```

先离线预检。获得付费生成授权后，创建输出目录，将 `--dry-run` 换成 `--confirm-paid`。保存任务 ID 与幂等键。提交状态不明时使用原请求和原幂等键。已获得任务 ID 时，用 [video_task.py](../icodeeasy-video-generations/scripts/video_task.py) 的 `poll TASK_ID --wait` 或 `download TASK_ID --output PATH` 恢复原任务。交付实际型号和本地文件绝对路径。详见[认证和任务恢复](../icodeeasy-video-generations/references/api.md)。

[查看价格](https://icodeeasy.ai/models/gemini-omni-flash-preview/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [在线试用](https://icodeeasy.ai/models/gemini-omni-flash-preview/?utm_source=icodeeasy_skills&utm_medium=owned#playground) · [API 参数](https://icodeeasy.ai/docs/model-gemini-omni-flash-preview/?utm_source=icodeeasy_skills&utm_medium=owned)
