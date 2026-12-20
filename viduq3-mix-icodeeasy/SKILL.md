---
name: viduq3-mix-icodeeasy
description: Generate Vidu Q3 Mix videos (viduq3-mix) on iCodeEasy from 1–7 reference images and a text prompt. Use when Vidu Q3 Mix is requested or invoking $viduq3-mix-icodeeasy.
---

# Vidu Q3 Mix · iCodeEasy

固定使用 `viduq3-mix`。同时安装 `icodeeasy-video-generations`，将 [viduq3_mix.py](../icodeeasy-video-generations/scripts/viduq3_mix.py) 解析为安装后的绝对路径，从用户项目目录运行。

提供 1–7 张普通参考图，每张传一次 `--reference-image`。用 `--prompt` 或 `--prompt-file` 描述动作、镜头和场景，最多 5000 个 Unicode 字符。此型号不接受纯文字、首尾帧或音轨开关。

支持 720p、1080p、1–16 秒，默认 720p、5 秒。比例可选 `1:1`、`9:16`、`16:9`、`3:4`、`4:3`，默认 `16:9`。

图片须为同一账户的素材，每张最多 10 MB。用 `POST /v1/videos/assets` 上传，multipart 先传 `kind=image`，再传 `file`。将响应的 `id` 直接用作图片参数，图片网址和文件路径不能代替素材 ID。示例中的 `vasset_…` 仅供离线预检。

```bash
python3 /absolute/path/to/icodeeasy-video-generations/scripts/viduq3_mix.py --json run \
  --prompt "参考图中的小船划过晨雾，镜头沿水面平移" --reference-image vasset_0123456789abcdef0123456789abcdef --ratio 16:9 \
  --duration 5 --dry-run --output ./out/viduq3-mix.mp4
```

用户授权付费生成后，使用真实素材 ID（如需图片），创建输出目录，用 `--confirm-paid` 替换 `--dry-run`。保留任务 ID 和幂等键。轮询或下载中断时，用 [video_task.py](../icodeeasy-video-generations/scripts/video_task.py) 的 `poll TASK_ID --wait` 或 `download TASK_ID --output PATH` 恢复原任务。提交结果不确定时使用原请求和原幂等键。交付本地视频绝对路径和实际型号。详见[认证与任务恢复](../icodeeasy-video-generations/references/api.md)。

[查看价格](https://icodeeasy.ai/models/viduq3-mix/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [在线试用](https://icodeeasy.ai/models/viduq3-mix/?utm_source=icodeeasy_skills&utm_medium=owned#playground) · [API 参数](https://icodeeasy.ai/docs/model-viduq3-mix/?utm_source=icodeeasy_skills&utm_medium=owned)
