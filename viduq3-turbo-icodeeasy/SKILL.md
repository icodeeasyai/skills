---
name: viduq3-turbo-icodeeasy
description: Generate Vidu Q3 Turbo videos (viduq3-turbo) on iCodeEasy from text, a first frame, or paired first and last frames. Use when Vidu Q3 Turbo is requested or invoking $viduq3-turbo-icodeeasy.
---

# Vidu Q3 Turbo · iCodeEasy

固定使用 `viduq3-turbo`。同时安装 `icodeeasy-video-generations`，将 [viduq3_turbo.py](../icodeeasy-video-generations/scripts/viduq3_turbo.py) 解析为安装后的绝对路径，从用户项目目录运行。

纯文字生成时，用 `--prompt` 或 `--prompt-file` 描述镜头，比例可选 `1:1`、`9:16`、`16:9`、`3:4`、`4:3`，默认 `16:9`。帧引导时传一张 `--first-frame`，可再加一张 `--last-frame`，此时提示词可省略，画面跟随首帧，省略 `--ratio`。本型号不接受普通参考图。

提示词最多 2000 个 Unicode 字符。支持 540p、720p、1080p 和 1–16 秒，默认 720p、5 秒，默认生成音轨，使用 `--no-generate-audio` 关闭。

图片须为同一账户的素材，每张最多 10 MB。用 `POST /v1/videos/assets` 上传，multipart 先传 `kind=image`，再传 `file`。将响应的 `id` 直接用作图片参数，图片网址和文件路径不能代替素材 ID。

```bash
python3 /absolute/path/to/icodeeasy-video-generations/scripts/viduq3_turbo.py --json run \
  --prompt "一只蓝色纸飞机沿楼梯盘旋下降，俯拍" --ratio 9:16 --no-generate-audio \
  --duration 5 --dry-run --output ./out/viduq3-turbo.mp4
```

用户授权付费生成后，使用真实素材 ID（如需图片），创建输出目录，用 `--confirm-paid` 替换 `--dry-run`。保留任务 ID 和幂等键。轮询或下载中断时，用 [video_task.py](../icodeeasy-video-generations/scripts/video_task.py) 的 `poll TASK_ID --wait` 或 `download TASK_ID --output PATH` 恢复原任务。提交结果不确定时使用原请求和原幂等键。交付本地视频绝对路径和实际型号。详见[认证与任务恢复](../icodeeasy-video-generations/references/api.md)。

[查看价格](https://icodeeasy.ai/models/viduq3-turbo/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [在线试用](https://icodeeasy.ai/models/viduq3-turbo/?utm_source=icodeeasy_skills&utm_medium=owned#playground) · [API 参数](https://icodeeasy.ai/docs/model-viduq3-turbo/?utm_source=icodeeasy_skills&utm_medium=owned)
