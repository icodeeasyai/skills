---
name: image25-sunburst-original-icodeeasy
description: Use when generating or editing static PNGs with GPT Image 2.5 Sunburst Original (gpt-image-2.5-sunburst-original) on iCodeEasy or invoking $image25-sunburst-original-icodeeasy.
---

# GPT Image 2.5 Sunburst Original

此入口固定使用 `gpt-image-2.5-sunburst-original`，按实际用量结算。

文生图用 `generate`。参考图编辑用 `edit`，用 `--image-file` 或 `--image-url` 添加最多八张 PNG、JPEG 或 WebP 参考图。默认输出 1K PNG，用 `--resolution` 选择 1K、2K 或 4K。 [API 参考](../icodeeasy-image-generations/references/api.md#gpt-image-2x-original)

使用此[生成脚本](../icodeeasy-image-generations/scripts/generate_image.py)的实际绝对路径，在用户项目目录执行，并换成用户的提示词。

默认原样上传本地参考图。用户明确要求缩小参考图时加 `--optimize-references`，脚本按比例缩小超过 2,097,152 像素的普通静态参考图。用户说“不要压缩”或“原图直传”时直接加 `--keep-original`。遮罩参考图也用该选项。

```bash
python3 /absolute/path/to/icodeeasy-image-generations/scripts/generate_image.py generate \
  --model gpt-image-2.5-sunburst-original --prompt "窗边的陶瓷茶壶，柔和的自然光" \
  --async --wait --download-dir ./out/images --json
```

用户明确要求生成或编辑图片时提交请求。用 `--dry-run --json` 可离线预检。完成后展示本地图片的绝对路径并注明模型。等待或下载中断时，用同一脚本的 `poll TASK_ID --wait --download-dir ./out/images --json` 恢复任务。

仅在用户明确要求 Pixel Snap 或像素网格校正时，用 Node.js 运行[本地脚本](../icodeeasy-image-generations/scripts/pixel_snap.mjs)，按[使用说明](../icodeeasy-image-generations/SKILL.md#pixel-snap)把现有或已下载的静态 PNG、JPEG 或 WebP 另存为新 PNG。保留原图，勿重复提交生图请求。

[查看价格](https://icodeeasy.ai/models/gpt-image-2-5-sunburst-original/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [API 参数](https://icodeeasy.ai/docs/model-gpt-image-2-5-sunburst-original/?utm_source=icodeeasy_skills&utm_medium=owned) · [在线试用](https://icodeeasy.ai/models/gpt-image-2-5-sunburst-original/?utm_source=icodeeasy_skills&utm_medium=owned#playground)
