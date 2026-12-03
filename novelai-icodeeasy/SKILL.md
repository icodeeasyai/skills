---
name: novelai-icodeeasy
description: Use when the user requests NovelAI V5 or V4.5 image generation, editing, reference images, or live previews on iCodeEasy, or invokes $novelai-icodeeasy.
---

# NovelAI via iCodeEasy

用户只说 NovelAI 时选 V5 Full。用户指定版本或 Full / Curated 时保留其选择。四款型号均支持文生图和图生图。

| 型号 | `model` | 默认文生图单张售价 |
| --- | --- | ---: |
| NovelAI V5 Full | `nai-diffusion-5-full` | ¥0.0588 |
| NovelAI V5 Curated | `nai-diffusion-5-curated` | ¥0.0588 |
| NovelAI V4.5 Full | `nai-diffusion-4-5-full` | ¥0.0294 |
| NovelAI V4.5 Curated | `nai-diffusion-4-5-curated` | ¥0.0294 |

默认生成一张 1024×1024 PNG，23 步。只在用户要求生成或编辑时提交付费请求。用自己的 iCodeEasy API Key 设置 `ICODEEASY_API_KEY`，避免在代码、日志和聊天中显示密钥。

## 生成和编辑

默认走异步接口，便于保存任务 ID 后继续轮询。

```bash
curl --fail-with-body -sS 'https://api.icodeeasy.ai/v1/images/generations?async=1' \
  -H "Authorization: Bearer ${ICODEEASY_API_KEY:?Set your iCodeEasy API key}" \
  -H 'Content-Type: application/json' \
  --data-binary @- <<'JSON'
{
  "model": "nai-diffusion-5-full",
  "prompt": "窗边的蓝釉茶壶，水彩插画，柔和日光"
}
JSON
```

- 用 `size` 指定尺寸，如 `832x1216`。两边是 64 的倍数，单边最大 3072，总像素最多 3,145,728。`steps` 支持 1–50，`n` 支持 1–4。可选 `negative_prompt`、`seed`、`sampler`、`guidance` 和 `cfg_rescale`。使用 `"quality_tags": true` 时选择文生图并省略 `cfg_rescale`。
- 图生图用 `POST /v1/images/edits`，提交一张底图。JSON 用 `image_input` 或 `image_urls` 数组，multipart 用 `image[]`。通过 `strength` 控制改动幅度。蒙版局部重绘支持 V5 Full、V4.5 Full 和 V4.5 Curated。提交与底图同尺寸的黑白 PNG 蒙版，白色区域重绘，JSON 用 `mask` 或 `mask_url`，multipart 用 `mask`。
- 在文生图请求里用 `characters` 数组分别写各角色的 `prompt` 和可选 `negative_prompt`。V5 最多 32 个，V4.5 最多 6 个。手动摆位时设 `auto_character_positions: false`，并给每个角色提供 0–1 的 `x` 和 `y`。
- V4.5 文生图用 `references` 数组。每项传 `image_url` 和 `role`。精准参考最多 4 张，`role` 取 `character`、`style` 或 `character_and_style`。Vibe 使用 `vibe`，每次请求选一种参考方式，使用 Vibe 时省略 `cfg_rescale`。
- 高级请求用同一请求体，向对应路径加 `?estimate=1` 查询 `cost_rmb`。报价会返回人民币费用且不会创建生成任务。提交付费请求时，用 `max_cost_rmb` 设置费用上限。

## 保存结果和重连

- 异步提交后保存 `task_id`，用同一 API Key 轮询 `GET /v1/images/tasks/{task_id}` 直到 `completed`。同步请求用 `?sync=1`，从 `data[].url` 读取结果。
- 需要直接接收 SSE 时，提交 JSON `"stream": true` 或 multipart `stream=true`，并用支持实时读取的客户端，例如 `curl --no-buffer`。保存事件里的 `task_id`。V4.5 文生图的 `preview` 事件用 `preview_url` 提供内联预览，`done` 返回最终结果。V5 和编辑任务可用 SSE 查询状态与最终结果。
- 断线后用同一 API Key 请求 `GET /v1/images/tasks/{task_id}/events` 或继续轮询原任务。如果初次提交超时且未收到任务 ID，先从使用记录确认原请求的结果，再决定是否重试。
- 从异步或流式任务读取 `result_urls` 下载多张图，单张图可用 `result_url`。用匿名 GET 下载最终结果，展示本地文件和模型名称，把长期图片链接当作敏感信息处理。

完整参数和请求示例见 [NovelAI API 文档](https://icodeeasy.ai/docs/image-generation/#novelai-images)。
