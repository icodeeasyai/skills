---
name: grok-imagine-image-2-0-icodeeasy
description: Use to generate or edit images with Grok Imagine 2.0 (grok-imagine-image-2.0) on iCodeEasy or when invoking $grok-imagine-image-2-0-icodeeasy.
---

# Grok Imagine 2.0

固定使用 `grok-imagine-image-2.0`。用 `generate` 提交文字或最多 3 张参考图。支持 `--resolution 1k`（默认）和 `2k`，比例默认 `auto`，另支持 `19.5:9`、`9:19.5` 等比例。只有纯文字输入可加 `--quality low` 或 `--quality medium`，带图时省略该选项。

参考图用 `--image-file ./reference.png` 或 `--image-url HTTPS_URL` 传入，使用 PNG、JPEG 或 WebP。

同时安装 `icodeeasy-image-generations`。将[共享图片脚本](../icodeeasy-image-generations/scripts/generate_image.py)解析为绝对路径，从用户项目目录离线预检。

```bash
python3 /absolute/path/to/icodeeasy-image-generations/scripts/generate_image.py generate \
  --base-url https://api.icodeeasy.ai --model grok-imagine-image-2.0 --prompt "下雪的傍晚，泛着暖光的街角面包店" \
  --resolution 2k --quality medium --aspect-ratio 16:9 --async --wait --download-dir ./out/images --json --dry-run
```

用户明确要求付费生成时才移除 `--dry-run`。认证依次读取 `OPENAI_API_KEY`、`ANTHROPIC_AUTH_TOKEN`。中断时用同一脚本的 `poll TASK_ID --base-url https://api.icodeeasy.ai --wait --download-dir ./out/images --json` 取回原任务。交付实际型号和 `downloads` 中的本地文件绝对路径。

仅在用户明确要求 Pixel Snap 或像素网格校正时，用 Node.js 运行[本地脚本](../icodeeasy-image-generations/scripts/pixel_snap.mjs)，按[使用说明](../icodeeasy-image-generations/SKILL.md#pixel-snap)把现有或已下载的静态 PNG、JPEG 或 WebP 另存为新 PNG。保留原图，勿重复提交生图请求。

[查看价格](https://icodeeasy.ai/models/grok-imagine-image-2-0/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [在线试用](https://icodeeasy.ai/models/grok-imagine-image-2-0/?utm_source=icodeeasy_skills&utm_medium=owned#playground) · [API 参数](https://icodeeasy.ai/docs/model-grok-imagine-image-2-0/?utm_source=icodeeasy_skills&utm_medium=owned)
