---
name: qwen-image-3-0-pro-icodeeasy
description: Use to generate or edit images with Qwen Image 3.0 Pro (qwen-image-3.0-pro) on iCodeEasy or when invoking $qwen-image-3-0-pro-icodeeasy.
---

# Qwen Image 3.0 Pro

固定使用 `qwen-image-3.0-pro`。文生图和参考图编辑均用 `generate`，最多 3 张参考图。支持 `--resolution 1k`（默认）或 `2k`，比例可选 `1:1`、`2:3`、`3:2`、`3:4`、`4:3`、`9:16` 和 `16:9`。精确尺寸改用 `--size 1536x1024`，宽高各为 512–2048 像素，省略分辨率和比例。

参考图用 `--image-file ./reference.png` 或 `--image-url HTTPS_URL` 传入，使用 PNG、JPEG 或 WebP。

同时安装 `icodeeasy-image-generations`。将[共享图片脚本](../icodeeasy-image-generations/scripts/generate_image.py)解析为绝对路径，从用户项目目录离线预检。

```bash
python3 /absolute/path/to/icodeeasy-image-generations/scripts/generate_image.py generate \
  --base-url https://api.icodeeasy.ai --model qwen-image-3.0-pro --prompt "一张印有「四季花房」字样的花店海报，木刻插画" \
  --resolution 2k --aspect-ratio 3:4 --async --wait --download-dir ./out/images --json --dry-run
```

用户明确要求付费生成时才移除 `--dry-run`。认证依次读取 `OPENAI_API_KEY`、`ANTHROPIC_AUTH_TOKEN`。中断时用同一脚本的 `poll TASK_ID --base-url https://api.icodeeasy.ai --wait --download-dir ./out/images --json` 取回原任务。交付实际型号和 `downloads` 中的本地文件绝对路径。

仅在用户明确要求 Pixel Snap 或像素网格校正时，用 Node.js 运行[本地脚本](../icodeeasy-image-generations/scripts/pixel_snap.mjs)，按[使用说明](../icodeeasy-image-generations/SKILL.md#pixel-snap)把现有或已下载的静态 PNG、JPEG 或 WebP 另存为新 PNG。保留原图，勿重复提交生图请求。

[查看价格](https://icodeeasy.ai/models/qwen-image-3-0-pro/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [在线试用](https://icodeeasy.ai/models/qwen-image-3-0-pro/?utm_source=icodeeasy_skills&utm_medium=owned#playground) · [API 参数](https://icodeeasy.ai/docs/model-qwen-image-3-0-pro/?utm_source=icodeeasy_skills&utm_medium=owned)
