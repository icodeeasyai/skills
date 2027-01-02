---
name: gemini-3-1-flash-lite-image-icodeeasy
description: Use to generate images with Gemini 3.1 Flash Lite (gemini-3.1-flash-lite-image) on iCodeEasy or when invoking $gemini-3-1-flash-lite-image-icodeeasy.
---

# Gemini 3.1 Flash Lite

固定使用 `gemini-3.1-flash-lite-image`。此入口按公开目录用 `generate` 生成 1K 图片，仅提交文字提示。用 `--aspect-ratio` 指定画幅，默认 `1:1`。

同时安装 `icodeeasy-image-generations`。将[共享图片脚本](../icodeeasy-image-generations/scripts/generate_image.py)解析为绝对路径，从用户项目目录离线预检。

```bash
python3 /absolute/path/to/icodeeasy-image-generations/scripts/generate_image.py generate \
  --base-url https://api.icodeeasy.ai --model gemini-3.1-flash-lite-image --prompt "窗边小盆栽的方形彩铅插画" \
  --resolution 1k --aspect-ratio 1:1 --async --wait --download-dir ./out/images --json --dry-run
```

用户明确要求付费生成时才移除 `--dry-run`。认证依次读取 `OPENAI_API_KEY`、`ANTHROPIC_AUTH_TOKEN`。中断时用同一脚本的 `poll TASK_ID --base-url https://api.icodeeasy.ai --wait --download-dir ./out/images --json` 取回原任务。交付实际型号和 `downloads` 中的本地文件绝对路径。

仅在用户明确要求 Pixel Snap 或像素网格校正时，用 Node.js 运行[本地脚本](../icodeeasy-image-generations/scripts/pixel_snap.mjs)，按[使用说明](../icodeeasy-image-generations/SKILL.md#pixel-snap)把现有或已下载的静态 PNG、JPEG 或 WebP 另存为新 PNG。保留原图，勿重复提交生图请求。

[查看价格](https://icodeeasy.ai/models/gemini-3-1-flash-lite-image/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [在线试用](https://icodeeasy.ai/models/gemini-3-1-flash-lite-image/?utm_source=icodeeasy_skills&utm_medium=owned#playground) · [API 参数](https://icodeeasy.ai/docs/model-gemini-3-1-flash-lite-image/?utm_source=icodeeasy_skills&utm_medium=owned)
