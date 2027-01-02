---
name: grok-imagine-1-0-icodeeasy
description: Use to generate images with Grok Imagine 1.0 (grok-imagine-1.0) on iCodeEasy or when invoking $grok-imagine-1-0-icodeeasy.
---

# Grok Imagine 1.0

固定使用 `grok-imagine-1.0`。此入口按公开目录使用 `generate` 文生图。支持 `--resolution 1k`（默认）和 `2k`，比例可选 `1:1`（默认）、`16:9`、`9:16`、`3:2` 和 `2:3`。

同时安装 `icodeeasy-image-generations`。将[共享图片脚本](../icodeeasy-image-generations/scripts/generate_image.py)解析为绝对路径，从用户项目目录离线预检。

```bash
python3 /absolute/path/to/icodeeasy-image-generations/scripts/generate_image.py generate \
  --base-url https://api.icodeeasy.ai --model grok-imagine-1.0 --prompt "一条开满紫藤花的街道，日落光影" \
  --resolution 1k --aspect-ratio 3:2 --async --wait --download-dir ./out/images --json --dry-run
```

用户明确要求付费生成时才移除 `--dry-run`。认证依次读取 `OPENAI_API_KEY`、`ANTHROPIC_AUTH_TOKEN`。中断时用同一脚本的 `poll TASK_ID --base-url https://api.icodeeasy.ai --wait --download-dir ./out/images --json` 取回原任务。交付实际型号和 `downloads` 中的本地文件绝对路径。

仅在用户明确要求 Pixel Snap 或像素网格校正时，用 Node.js 运行[本地脚本](../icodeeasy-image-generations/scripts/pixel_snap.mjs)，按[使用说明](../icodeeasy-image-generations/SKILL.md#pixel-snap)把现有或已下载的静态 PNG、JPEG 或 WebP 另存为新 PNG。保留原图，勿重复提交生图请求。

[查看价格](https://icodeeasy.ai/models/grok-imagine-1-0/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [在线试用](https://icodeeasy.ai/models/grok-imagine-1-0/?utm_source=icodeeasy_skills&utm_medium=owned#playground) · [API 参数](https://icodeeasy.ai/docs/model-grok-imagine-1-0/?utm_source=icodeeasy_skills&utm_medium=owned)
