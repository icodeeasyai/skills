---
name: gemini-omni-1-1-flash-icodeeasy
description: Generate Gemini Omni 1.1 Flash videos (gemini-omni-1.1-flash) on iCodeEasy from text, a first frame, or one or three reference images. Use when Gemini Omni 1.1 Flash is requested or invoking $gemini-omni-1-1-flash-icodeeasy.
---

# Gemini Omni 1.1 Flash · iCodeEasy

固定使用 `gemini-omni-1.1-flash`。同时安装 `icodeeasy-video-generations`，将 [gemini_omni_1_1_flash.py](../icodeeasy-video-generations/scripts/gemini_omni_1_1_flash.py) 解析为安装后的绝对路径，从用户项目目录运行。

用提示词生成 4、6、8 或 10 秒的有声视频，默认 6 秒。分辨率可选 `360p`、`720p`、`1080p`、`4k`，默认 720p。

仅用文字时省略素材。需要固定起始画面时传一张 `--first-frame`，需要参考物体或风格时传 1 次或 3 次 `--reference-image`。两种方式分开使用。不支持尾帧、视频输入或来源任务续写。

画幅可选 `16:9`（默认）或 `9:16`。视频自带音轨，省略音轨开关。素材需先用同一账户上传到 `POST /v1/videos/assets`，multipart 先传 `kind=image`，再传 `file`。图片参数使用返回的 `id`，形如 `vasset_…`。

```bash
python3 /absolute/path/to/icodeeasy-video-generations/scripts/gemini_omni_1_1_flash.py --json run \
  --prompt "小帆船驶进薄雾，远处传来一声汽笛" --duration 6 --ratio 16:9 \
  --dry-run --output ./out/gemini-omni-1-1-flash.mp4
```

先离线预检。获得付费生成授权后，创建输出目录，将 `--dry-run` 换成 `--confirm-paid`。保存任务 ID 与幂等键。提交状态不明时使用原请求和原幂等键。已获得任务 ID 时，用 [video_task.py](../icodeeasy-video-generations/scripts/video_task.py) 的 `poll TASK_ID --wait` 或 `download TASK_ID --output PATH` 恢复原任务。交付实际型号和本地文件绝对路径。详见[认证和任务恢复](../icodeeasy-video-generations/references/api.md)。

[查看价格](https://icodeeasy.ai/models/gemini-omni-1-1-flash/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [在线试用](https://icodeeasy.ai/models/gemini-omni-1-1-flash/?utm_source=icodeeasy_skills&utm_medium=owned#playground) · [API 参数](https://icodeeasy.ai/docs/model-gemini-omni-1-1-flash/?utm_source=icodeeasy_skills&utm_medium=owned)
