---
name: minimax-h3-image-highspeed-icodeeasy
description: Use to generate or edit images with MiniMax H3 Image Highspeed (minimax-h3-image-highspeed) on iCodeEasy or when invoking $minimax-h3-image-highspeed-icodeeasy.
---

# MiniMax H3 Image Highspeed

固定使用 `minimax-h3-image-highspeed`。文本和参考图均用 `generate`，提示词最多 32000 字符，可附加最多 16 张参考图。分辨率有 `1k`、`2k`（默认）、`4k`，比例支持 `auto` 或 1:3 至 3:1。精确尺寸改用 `--size 1600x900`，总像素须为 655360–20000000，省略分辨率和比例。用 `--output-format` 选择 `jpeg`、`png` 或 `webp`。

参考图用 `--image-file ./reference.png` 或 `--image-url HTTPS_URL` 传入，使用 PNG、JPEG 或 WebP。

同时安装 `icodeeasy-image-generations`。将[共享图片脚本](../icodeeasy-image-generations/scripts/generate_image.py)解析为绝对路径，从用户项目目录离线预检。

```bash
python3 /absolute/path/to/icodeeasy-image-generations/scripts/generate_image.py generate \
  --base-url https://api.icodeeasy.ai --model minimax-h3-image-highspeed --prompt "装着透明汽水的小玻璃瓶，浅蓝背景" \
  --resolution 1k --aspect-ratio 1:1 --output-format webp --async --wait --download-dir ./out/images --json --dry-run
```

用户明确要求付费生成时才移除 `--dry-run`。认证依次读取 `OPENAI_API_KEY`、`ANTHROPIC_AUTH_TOKEN`。中断时用同一脚本的 `poll TASK_ID --base-url https://api.icodeeasy.ai --wait --download-dir ./out/images --json` 取回原任务。交付实际型号和 `downloads` 中的本地文件绝对路径。

仅在用户明确要求 Pixel Snap 或像素网格校正时，用 Node.js 运行[本地脚本](../icodeeasy-image-generations/scripts/pixel_snap.mjs)，按[使用说明](../icodeeasy-image-generations/SKILL.md#pixel-snap)把现有或已下载的静态 PNG、JPEG 或 WebP 另存为新 PNG。保留原图，勿重复提交生图请求。若用户未指定输出格式，可为此步骤选择 `--output-format png`。

[查看价格](https://icodeeasy.ai/models/minimax-h3-image-highspeed/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [在线试用](https://icodeeasy.ai/models/minimax-h3-image-highspeed/?utm_source=icodeeasy_skills&utm_medium=owned#playground) · [API 参数](https://icodeeasy.ai/docs/model-minimax-h3-image-highspeed/?utm_source=icodeeasy_skills&utm_medium=owned)
