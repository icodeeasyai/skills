---
name: veo3-1-fast-icodeeasy
description: Generate Veo 3.1 Fast videos (veo3.1-fast) on iCodeEasy from text, first and last frames, or up to three references. Use when Veo 3.1 Fast is requested or invoking $veo3-1-fast-icodeeasy.
---

# Veo 3.1 Fast · iCodeEasy

固定使用 `veo3.1-fast`。同时安装 `icodeeasy-video-generations`，将 [veo3_1_fast.py](../icodeeasy-video-generations/scripts/veo3_1_fast.py) 解析为安装后的绝对路径，从用户项目目录运行。

生成固定 8 秒、带原生音轨的视频。分辨率可选 `720p`、`1080p`、`4K`，默认 720p。按分辨率逐条计费。

每次均需提示词。纯文字生成省略素材。帧引导传一张 `--first-frame`，可同时传一张 `--last-frame`。参考模式使用 1–3 个 `--reference-image`，与帧引导分开。图片接受 PNG、JPEG 或 WebP，每张最多 10 MB。

画幅可选 `16:9`（默认）或 `9:16`。视频自带音轨，省略音轨开关。素材需先用同一账户上传到 `POST /v1/videos/assets`，multipart 先传 `kind=image`，再传 `file`。图片参数使用返回的 `id`，形如 `vasset_…`。

```bash
python3 /absolute/path/to/icodeeasy-video-generations/scripts/veo3_1_fast.py --json run \
  --prompt "海浪拍上岩石，镜头缓慢抬高，海鸥鸣叫着飞入画面" --duration 8 --resolution 4K \
  --dry-run --output ./out/veo3-1-fast.mp4
```

先离线预检。获得付费生成授权后，创建输出目录，将 `--dry-run` 换成 `--confirm-paid`。保存任务 ID 与幂等键。提交状态不明时使用原请求和原幂等键。已获得任务 ID 时，用 [video_task.py](../icodeeasy-video-generations/scripts/video_task.py) 的 `poll TASK_ID --wait` 或 `download TASK_ID --output PATH` 恢复原任务。交付实际型号和本地文件绝对路径。详见[认证和任务恢复](../icodeeasy-video-generations/references/api.md)。

[查看价格](https://icodeeasy.ai/models/veo3-1-fast/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [在线试用](https://icodeeasy.ai/models/veo3-1-fast/?utm_source=icodeeasy_skills&utm_medium=owned#playground) · [API 参数](https://icodeeasy.ai/docs/model-veo3-1-fast/?utm_source=icodeeasy_skills&utm_medium=owned)
