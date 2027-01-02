---
name: hy-image-v3-5-preview-icodeeasy
description: Use to generate or edit images with HY Image 3.5 Preview (hy-image-v3.5-preview) on iCodeEasy or when invoking $hy-image-v3-5-preview-icodeeasy.
---

# HY Image 3.5 Preview

固定使用 `hy-image-v3.5-preview`。用 `generate` 提交文字或最多 5 张参考图。支持 `--resolution 1k`（默认）、`2k`、`4k`，可用 `--seed` 指定非负整数。精确尺寸改用 `--size 1920x1080`，宽高各为 256–8192 像素，总像素最多 8294400，省略分辨率和比例。

参考图用 `--image-file ./reference.png` 或 `--image-url HTTPS_URL` 传入，使用 PNG、JPEG 或 WebP。

同时安装 `icodeeasy-image-generations`。将[共享图片脚本](../icodeeasy-image-generations/scripts/generate_image.py)解析为绝对路径，从用户项目目录离线预检。

```bash
python3 /absolute/path/to/icodeeasy-image-generations/scripts/generate_image.py generate \
  --base-url https://api.icodeeasy.ai --model hy-image-v3.5-preview --prompt "山雨过后，竹桥与浅溪，水墨横幅" \
  --resolution 2k --aspect-ratio 16:9 --seed 42 --async --wait --download-dir ./out/images --json --dry-run
```

用户明确要求付费生成时才移除 `--dry-run`。认证依次读取 `OPENAI_API_KEY`、`ANTHROPIC_AUTH_TOKEN`。中断时用同一脚本的 `poll TASK_ID --base-url https://api.icodeeasy.ai --wait --download-dir ./out/images --json` 取回原任务。交付实际型号和 `downloads` 中的本地文件绝对路径。

仅在用户明确要求 Pixel Snap 或像素网格校正时，用 Node.js 运行[本地脚本](../icodeeasy-image-generations/scripts/pixel_snap.mjs)，按[使用说明](../icodeeasy-image-generations/SKILL.md#pixel-snap)把现有或已下载的静态 PNG、JPEG 或 WebP 另存为新 PNG。保留原图，勿重复提交生图请求。

[查看价格](https://icodeeasy.ai/models/hy-image-v3-5-preview/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [在线试用](https://icodeeasy.ai/models/hy-image-v3-5-preview/?utm_source=icodeeasy_skills&utm_medium=owned#playground) · [API 参数](https://icodeeasy.ai/docs/model-hy-image-v3-5-preview/?utm_source=icodeeasy_skills&utm_medium=owned)
