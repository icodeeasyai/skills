---
name: image26-gif-sunburst-original-icodeeasy
description: Use when generating animated GIFs with GPT Image 2.6 Sunburst Original (gpt-image-2.6-sunburst-original) on iCodeEasy or invoking $image26-gif-sunburst-original-icodeeasy.
---

# GPT Image 2.6 Sunburst Original GIF

此入口固定使用 `gpt-image-2.6-sunburst-original`，按实际用量结算。

纯文生和带参考图的 GIF 都用 `generate`。用 `--image-file` 或 `--image-url` 添加最多八张 PNG、JPEG 或 WebP 参考图。尺寸自动设置，默认 9 帧、每帧 200 毫秒。 [API 参考](../icodeeasy-image-generations/references/image26-gif.md#image-26-original-gif)

使用此[生成脚本](../icodeeasy-image-generations/scripts/generate_image26_gif.py)的实际绝对路径，在用户项目目录执行，并换成用户的提示词。

默认原样上传本地参考图。用户明确要求缩小参考图时加 `--optimize-references`，脚本按比例缩小超过 2,097,152 像素的普通静态参考图。用户说“不要压缩”或“原图直传”时直接加 `--keep-original`。遮罩参考图也用该选项。

```bash
python3 /absolute/path/to/icodeeasy-image-generations/scripts/generate_image26_gif.py generate \
  --model gpt-image-2.6-sunburst-original --prompt "小船在平静的水面上缓缓摇晃，无缝循环" \
  --async --wait --download-dir ./out/images --json
```

用户明确要求生成 GIF 时提交请求。用 `--dry-run --json` 可离线预检。完成后展示本地 GIF 的绝对路径并注明模型。等待或下载中断时，用同一脚本的 `poll TASK_ID --wait --download-dir ./out/images --json` 恢复任务。

[查看价格](https://icodeeasy.ai/models/gpt-image-2-6-sunburst-original/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [API 参数](https://icodeeasy.ai/docs/model-gpt-image-2-6-sunburst-original/?utm_source=icodeeasy_skills&utm_medium=owned) · [在线试用](https://icodeeasy.ai/models/gpt-image-2-6-sunburst-original/?utm_source=icodeeasy_skills&utm_medium=owned#playground)
