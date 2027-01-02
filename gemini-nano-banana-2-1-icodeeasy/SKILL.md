---
name: gemini-nano-banana-2-1-icodeeasy
description: Use to generate or edit images with Gemini Nano Banana 2.1 (gemini-nano-banana-2.1) on iCodeEasy or when invoking $gemini-nano-banana-2-1-icodeeasy.
---

# Gemini Nano Banana 2.1

固定使用 `gemini-nano-banana-2.1`。先核对账户当前可用的模型。若此型号暂不可用，保留用户指定的型号并说明情况，不自动换用其他版本。用 `generate` 提交文字，或把上一轮成图作为参考图继续修改。支持 `--resolution 1k`（默认）、`2k` 或 `4k`。

参考图用 `--image-file ./reference.png` 或 `--image-url HTTPS_URL` 传入，使用 PNG、JPEG 或 WebP。

同时安装 `icodeeasy-image-generations`。将[共享图片脚本](../icodeeasy-image-generations/scripts/generate_image.py)解析为绝对路径，从用户项目目录离线预检。

```bash
python3 /absolute/path/to/icodeeasy-image-generations/scripts/generate_image.py generate \
  --base-url https://api.icodeeasy.ai --model gemini-nano-banana-2.1 --prompt "晴天里的白色天文台，清淡水彩" \
  --resolution 1k --aspect-ratio 1:1 --async --wait --download-dir ./out/images --json --dry-run
```

用户明确要求付费生成时才移除 `--dry-run`。认证依次读取 `OPENAI_API_KEY`、`ANTHROPIC_AUTH_TOKEN`。中断时用同一脚本的 `poll TASK_ID --base-url https://api.icodeeasy.ai --wait --download-dir ./out/images --json` 取回原任务。交付实际型号和 `downloads` 中的本地文件绝对路径。

仅在用户明确要求 Pixel Snap 或像素网格校正时，用 Node.js 运行[本地脚本](../icodeeasy-image-generations/scripts/pixel_snap.mjs)，按[使用说明](../icodeeasy-image-generations/SKILL.md#pixel-snap)把现有或已下载的静态 PNG、JPEG 或 WebP 另存为新 PNG。保留原图，勿重复提交生图请求。

[查看价格](https://icodeeasy.ai/models/gemini-nano-banana-2-1/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [在线试用](https://icodeeasy.ai/models/gemini-nano-banana-2-1/?utm_source=icodeeasy_skills&utm_medium=owned#playground) · [API 参数](https://icodeeasy.ai/docs/model-gemini-nano-banana-2-1/?utm_source=icodeeasy_skills&utm_medium=owned)
