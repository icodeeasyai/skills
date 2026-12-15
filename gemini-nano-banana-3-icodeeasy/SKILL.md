---
name: gemini-nano-banana-3-icodeeasy
description: Use when the user requests text-to-image generation with Gemini Nano Banana 3 (gemini-nano-banana-3) on iCodeEasy or invokes $gemini-nano-banana-3-icodeeasy.
---

# Gemini Nano Banana 3

固定使用 `gemini-nano-banana-3`。输入文字提示，每次生成一张 1024 × 1024 的 JPEG。 [查看价格](https://icodeeasy.ai/models/gemini-nano-banana-3/?utm_source=icodeeasy_skills&utm_medium=owned#pricing)

把[共享图片脚本](../icodeeasy-image-generations/scripts/generate_image.py)解析成实际绝对路径，从用户项目目录运行。两个 skill 安装在同一个 skills 根目录下。

```bash
python3 /absolute/path/to/icodeeasy-image-generations/scripts/generate_image.py generate \
  --model gemini-nano-banana-3 --prompt "清晨薄雾中的日式庭园，安静的摄影构图" \
  --async --wait --download-dir ./out/images --json
```

只核对请求时加 `--dry-run`。用户明确要求生成时用上面的命令提交，Key 依次从 `OPENAI_API_KEY`、`ANTHROPIC_AUTH_TOKEN` 读取。完成后把 `downloads` 里的本地 JPEG 路径解析为绝对路径，再交付结果。若等待或下载中断且已有任务 ID，用同一脚本的 `poll TASK_ID --wait --download-dir ./out/images --json` 恢复原任务。

[API 参数](https://icodeeasy.ai/docs/model-gemini-nano-banana-3/?utm_source=icodeeasy_skills&utm_medium=owned) · [在线试用](https://icodeeasy.ai/models/gemini-nano-banana-3/?utm_source=icodeeasy_skills&utm_medium=owned#playground)
