---
name: viduq4-preview-icodeeasy
description: Generate Vidu Q4 Preview videos (viduq4-preview) on iCodeEasy from a first frame or 1–15 reference images. Use when Vidu Q4 Preview is requested or invoking $viduq4-preview-icodeeasy.
---

# Vidu Q4 Preview · iCodeEasy

固定使用 `viduq4-preview`。同时安装 `icodeeasy-video-generations`，将 [viduq4_preview.py](../icodeeasy-video-generations/scripts/viduq4_preview.py) 解析为安装后的绝对路径，从用户项目目录运行。

从两种输入中选择一种，均需图片。

- 首帧模式传一张 `--first-frame`，提示词可省略，输出跟随首帧比例，省略 `--ratio`。
- 参考模式用 1–15 个 `--reference-image`，每张图传一次。即使只有一张，仍按普通参考图处理。须提供提示词，比例可选 `1:1`、`9:16`、`16:9`、`3:4`、`4:3`，默认 `16:9`。

提示词通过 `--prompt` 或 `--prompt-file` 传入，最多 20000 个 Unicode 字符。支持 540p、720p、1080p、2K、4K 和 3–16 秒，默认 720p、5 秒，默认有音轨，使用 `--no-generate-audio` 关闭。此型号不支持尾帧和参考音频。

图片须为同一账户的素材，每张最多 10 MB。用 `POST /v1/videos/assets` 上传，multipart 先传 `kind=image`，再传 `file`。将响应的 `id` 直接用作图片参数，图片网址和文件路径不能代替素材 ID。示例中的 `vasset_…` 仅供离线预检。

```bash
python3 /absolute/path/to/icodeeasy-video-generations/scripts/viduq4_preview.py --json run \
  --prompt "镜头环绕花瓶，窗外的光影缓慢移动" --first-frame vasset_0123456789abcdef0123456789abcdef --resolution 1080p \
  --duration 5 --dry-run --output ./out/viduq4-preview.mp4
```

用户授权付费生成后，使用真实素材 ID（如需图片），创建输出目录，用 `--confirm-paid` 替换 `--dry-run`。保留任务 ID 和幂等键。轮询或下载中断时，用 [video_task.py](../icodeeasy-video-generations/scripts/video_task.py) 的 `poll TASK_ID --wait` 或 `download TASK_ID --output PATH` 恢复原任务。提交结果不确定时使用原请求和原幂等键。交付本地视频绝对路径和实际型号。详见[认证与任务恢复](../icodeeasy-video-generations/references/api.md)。

[查看价格](https://icodeeasy.ai/models/viduq4-preview/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [在线试用](https://icodeeasy.ai/models/viduq4-preview/?utm_source=icodeeasy_skills&utm_medium=owned#playground) · [API 参数](https://icodeeasy.ai/docs/model-viduq4-preview/?utm_source=icodeeasy_skills&utm_medium=owned)
