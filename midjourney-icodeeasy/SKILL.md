---
name: midjourney-icodeeasy
description: Use to generate images with Midjourney (midjourney) on iCodeEasy or when invoking $midjourney-icodeeasy.
---

# Midjourney

固定使用 `midjourney`。仅用 `generate` 文生图。默认返回一张四宫格。需要四张独立图时用 `--midjourney-output separate`，在同一任务中下载四张图片，保留 `--n 1`。使用 Niji 8 时在提示词末尾加 `--niji 8`。

同时安装 `icodeeasy-image-generations`。将[共享图片脚本](../icodeeasy-image-generations/scripts/generate_image.py)解析为绝对路径，从用户项目目录离线预检。

```bash
python3 /absolute/path/to/icodeeasy-image-generations/scripts/generate_image.py generate \
  --base-url https://api.icodeeasy.ai --model midjourney --prompt "高山上的白色灯塔，云海，黄昏远景" \
  --midjourney-output separate --async --wait --download-dir ./out/images --json --dry-run
```

用户明确要求付费生成时才移除 `--dry-run`。认证依次读取 `OPENAI_API_KEY`、`ANTHROPIC_AUTH_TOKEN`。中断时用同一脚本的 `poll TASK_ID --base-url https://api.icodeeasy.ai --wait --download-dir ./out/images --json` 取回原任务。交付实际型号和 `downloads` 中的本地文件绝对路径。

仅在用户明确要求 Pixel Snap 或像素网格校正时，用 Node.js 运行[本地脚本](../icodeeasy-image-generations/scripts/pixel_snap.mjs)，按[使用说明](../icodeeasy-image-generations/SKILL.md#pixel-snap)把现有或已下载的静态 PNG、JPEG 或 WebP 另存为新 PNG。保留原图，勿重复提交生图请求。

[查看价格](https://icodeeasy.ai/models/midjourney/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [在线试用](https://icodeeasy.ai/models/midjourney/?utm_source=icodeeasy_skills&utm_medium=owned#playground) · [API 参数](https://icodeeasy.ai/docs/model-midjourney/?utm_source=icodeeasy_skills&utm_medium=owned)
