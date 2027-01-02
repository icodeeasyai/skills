---
name: gemini-nano-banana-3-ext-icodeeasy
description: Use to generate square JPEGs or edit a single image at 1K with Gemini Nano Banana 3 Ext (gemini-nano-banana-3-ext) on iCodeEasy or when invoking $gemini-nano-banana-3-ext-icodeeasy.
---

# Gemini Nano Banana 3 Ext

固定使用 `gemini-nano-banana-3-ext` 和 `generate`，按分辨率逐张计费。每次返回一张正方形 JPEG。`--resolution` 支持 `1k`（默认，1024×1024）、`2k`（2048×2048）、`4k`（4096×4096）和 `8k`（8192×8192）。

1K 可加一张参考图，用 `--image-file ./reference.jpg` 或 `--image-url HTTPS_URL` 传入 PNG、JPEG 或 WebP。Ext 不支持透明背景。遇到需要透明 PNG 的请求，先向用户说明 Original 的能力与计价差异，保留用户指定的型号。

同时安装 `icodeeasy-image-generations`。将[共享图片脚本](../icodeeasy-image-generations/scripts/generate_image.py)解析为绝对路径，从用户项目目录离线预检。

```bash
python3 /absolute/path/to/icodeeasy-image-generations/scripts/generate_image.py generate \
  --base-url https://api.icodeeasy.ai --model gemini-nano-banana-3-ext --prompt "窗边的蓝釉陶杯，柔和的晨光" \
  --resolution 1k --async --wait --download-dir ./out/images --json --dry-run
```

用户明确要求付费生成时才移除 `--dry-run`。认证依次读取 `OPENAI_API_KEY`、`ANTHROPIC_AUTH_TOKEN`。中断时用同一脚本的 `poll TASK_ID --base-url https://api.icodeeasy.ai --wait --download-dir ./out/images --json` 取回原任务。交付实际型号和 `downloads` 中的本地文件绝对路径。

仅在用户明确要求 Pixel Snap 或像素网格校正时，用 Node.js 运行[本地脚本](../icodeeasy-image-generations/scripts/pixel_snap.mjs)，按[使用说明](../icodeeasy-image-generations/SKILL.md#pixel-snap)把现有或已下载的静态 PNG、JPEG 或 WebP 另存为新 PNG。保留原图，勿重复提交生图请求。

[查看价格](https://icodeeasy.ai/models/gemini-nano-banana-3-ext/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [在线试用](https://icodeeasy.ai/models/gemini-nano-banana-3-ext/?utm_source=icodeeasy_skills&utm_medium=owned#playground) · [API 参数](https://icodeeasy.ai/docs/model-gemini-nano-banana-3-ext/?utm_source=icodeeasy_skills&utm_medium=owned)
