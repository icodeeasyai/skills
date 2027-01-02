---
name: gemini-nano-banana-3-icodeeasy
description: Use to generate or edit images with Gemini Nano Banana 3 Original (gemini-nano-banana-3) on iCodeEasy or when invoking $gemini-nano-banana-3-icodeeasy.
---

# Gemini Nano Banana 3 Original

固定使用 `gemini-nano-banana-3`。文生图用 `generate`。分辨率与画幅固定对应，`1k`（默认）为 1024×1024，`2k` 为 2720×1530，`4k` 为 3060×5440，`8k` 为 8192×8192。脚本按分辨率填入画幅。普通 1K JPEG 文生图按张计费，其他请求按实际用量结算并按分辨率封顶。默认输出 JPEG，1K 或 8K 可加 `--transparent` 输出透明 PNG。编辑用 `edit --resolution 1k` 并传入一张参考图。

参考图用 `--image-file ./reference.png` 或 `--image-url HTTPS_URL` 传入，使用 PNG、JPEG 或 WebP。

同时安装 `icodeeasy-image-generations`。将[共享图片脚本](../icodeeasy-image-generations/scripts/generate_image.py)解析为绝对路径，从用户项目目录离线预检。

```bash
python3 /absolute/path/to/icodeeasy-image-generations/scripts/generate_image.py generate \
  --base-url https://api.icodeeasy.ai --model gemini-nano-banana-3 --prompt "清晨薄雾中的日式庭园，安静的摄影构图" \
  --resolution 1k --async --wait --download-dir ./out/images --json --dry-run
```

用户明确要求付费生成时才移除 `--dry-run`。认证依次读取 `OPENAI_API_KEY`、`ANTHROPIC_AUTH_TOKEN`。中断时用同一脚本的 `poll TASK_ID --base-url https://api.icodeeasy.ai --wait --download-dir ./out/images --json` 取回原任务。交付实际型号和 `downloads` 中的本地文件绝对路径。

仅在用户明确要求 Pixel Snap 或像素网格校正时，用 Node.js 运行[本地脚本](../icodeeasy-image-generations/scripts/pixel_snap.mjs)，按[使用说明](../icodeeasy-image-generations/SKILL.md#pixel-snap)把现有或已下载的静态 PNG、JPEG 或 WebP 另存为新 PNG。保留原图，勿重复提交生图请求。

[查看价格](https://icodeeasy.ai/models/gemini-nano-banana-3/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [在线试用](https://icodeeasy.ai/models/gemini-nano-banana-3/?utm_source=icodeeasy_skills&utm_medium=owned#playground) · [API 参数](https://icodeeasy.ai/docs/model-gemini-nano-banana-3/?utm_source=icodeeasy_skills&utm_medium=owned)
