---
name: muse-image-icodeeasy
description: Use to generate or edit images with Muse Image (muse-image) on iCodeEasy or when invoking $muse-image-icodeeasy.
---

# Muse Image

固定使用 `muse-image`。用 `generate` 提交文字或最多 9 张参考图，本地与内联图片合计最多 11 MiB。分辨率自动选择，省略 `--resolution`。比例支持 `auto`（默认）、`1:1`、`2:3`、`3:2`、`3:4`、`4:3`、`9:16` 和 `16:9`。

参考图用 `--image-file ./reference.png` 或 `--image-url HTTPS_URL` 传入，使用 PNG、JPEG 或 WebP。

同时安装 `icodeeasy-image-generations`。将[共享图片脚本](../icodeeasy-image-generations/scripts/generate_image.py)解析为绝对路径，从用户项目目录离线预检。

```bash
python3 /absolute/path/to/icodeeasy-image-generations/scripts/generate_image.py generate \
  --base-url https://api.icodeeasy.ai --model muse-image --prompt "桌边一盏贝壳台灯，薄纸拼贴画" \
  --aspect-ratio 3:2 --async --wait --download-dir ./out/images --json --dry-run
```

用户明确要求付费生成时才移除 `--dry-run`。认证依次读取 `OPENAI_API_KEY`、`ANTHROPIC_AUTH_TOKEN`。中断时用同一脚本的 `poll TASK_ID --base-url https://api.icodeeasy.ai --wait --download-dir ./out/images --json` 取回原任务。交付实际型号和 `downloads` 中的本地文件绝对路径。

仅在用户明确要求 Pixel Snap 或像素网格校正时，用 Node.js 运行[本地脚本](../icodeeasy-image-generations/scripts/pixel_snap.mjs)，按[使用说明](../icodeeasy-image-generations/SKILL.md#pixel-snap)把现有或已下载的静态 PNG、JPEG 或 WebP 另存为新 PNG。保留原图，勿重复提交生图请求。

[查看价格](https://icodeeasy.ai/models/muse-image/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [在线试用](https://icodeeasy.ai/models/muse-image/?utm_source=icodeeasy_skills&utm_medium=owned#playground) · [API 参数](https://icodeeasy.ai/docs/model-muse-image/?utm_source=icodeeasy_skills&utm_medium=owned)
