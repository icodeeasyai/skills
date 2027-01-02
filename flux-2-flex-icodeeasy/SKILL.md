---
name: flux-2-flex-icodeeasy
description: Use when the user requests static image generation or reference-based image generation on iCodeEasy with the exact model FLUX 2 Flex (flux-2-flex), or explicitly invokes $flux-2-flex-icodeeasy.
---

# FLUX 2 Flex via iCodeEasy

固定使用 `--model flux-2-flex`。`--size WIDTHxHEIGHT` 控制输出像素尺寸，默认 `1024x1024`。可用 `--seed` 固定随机种子。

从本 skill 目录解析共享脚本 [generate_image.py](../icodeeasy-image-generations/scripts/generate_image.py) 的绝对路径，再从用户项目目录运行。文生图和参考图生图都用 `generate`。参考图用可重复的 `--image-file` 或 `--image-url` 提交。每个任务生成一张图。

仅有一张本地静态参考图且超过 2,097,152 像素时，脚本默认按比例缩小。用户说“不要压缩”或“原图直传”时直接加 `--keep-original`。遮罩参考图也用该选项。

```bash
python3 /absolute/path/to/icodeeasy-image-generations/scripts/generate_image.py generate \
  --model flux-2-flex --size 1024x1024 \
  --prompt "窗边的蓝釉陶杯，柔和侧光" \
  --async --wait --download-dir ./out/images --json
```

用户明确要求生图时可调用 API。仅查看参数可加 `--dry-run` 离线检查。成功后展示本地绝对路径并注明型号。已有任务 ID 时，用同一脚本的 `poll TASK_ID --wait --download-dir ./out/images --json` 恢复原任务。尺寸、比例和参考图限制见 [FLUX API 参考](../icodeeasy-image-generations/references/api.md#flux)。

仅在用户明确要求 Pixel Snap 或像素网格校正时，用 Node.js 运行[本地脚本](../icodeeasy-image-generations/scripts/pixel_snap.mjs)，按[使用说明](../icodeeasy-image-generations/SKILL.md#pixel-snap)把现有或已下载的静态 PNG、JPEG 或 WebP 另存为新 PNG。保留原图，勿重复提交生图请求。

[查看价格](https://icodeeasy.ai/models/flux-2-flex/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [API 参数](https://icodeeasy.ai/docs/model-flux-2-flex/?utm_source=icodeeasy_skills&utm_medium=owned) · [在线试用](https://icodeeasy.ai/models/flux-2-flex/?utm_source=icodeeasy_skills&utm_medium=owned#playground)
