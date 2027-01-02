---
name: novelai-v4-5-curated-icodeeasy
description: Use when the user requests image generation, editing, reference images, or live previews on iCodeEasy with the exact model NovelAI V4.5 Curated (nai-diffusion-4-5-curated), or invokes $novelai-v4-5-curated-icodeeasy.
---

# NovelAI V4.5 Curated via iCodeEasy

固定使用 `model` 为 `nai-diffusion-4-5-curated`。默认生成一张 1024×1024 PNG，23 步，每张成功结果 ¥0.0294。只有用户要求生成或编辑时才提交付费请求。把 iCodeEasy API Key 设为 `ICODEEASY_API_KEY`，避免在代码、日志和聊天中显示密钥。

## 文生图

默认使用异步生成，便于保存任务 ID 并在中断后继续查询。

```bash
curl --fail-with-body -sS 'https://api.icodeeasy.ai/v1/images/generations?async=1' \
  -H "Authorization: Bearer ${ICODEEASY_API_KEY:?Set your iCodeEasy API key}" \
  -H 'Content-Type: application/json' \
  --data-binary @- <<'JSON'
{
  "model": "nai-diffusion-4-5-curated",
  "prompt": "窗边的蓝釉茶壶，水彩插画，柔和日光"
}
JSON
```

`size` 用 `832x1216` 等像素尺寸，两边为 64 的倍数，单边至多 3072，总像素至多 3,145,728。`steps` 支持 1–50，`n` 支持 1–4。也可填写 `negative_prompt`、`seed`、`sampler`、`guidance` 和 `cfg_rescale`。文生图启用 `"quality_tags": true` 时省略 `cfg_rescale`。

`characters` 最多 6 个，每项写 `prompt` 和可选的 `negative_prompt`。手动摆位时设 `auto_character_positions: false`，并为每个角色提供 0–1 的 `x` 和 `y`。

精准参考或 Vibe 用文生图请求中的 `references`，每项传 `image_url` 和 `role`。最多 4 张，`strength` 和 `information_extracted` 范围为 0–1。精准参考的角色取 `character`、`style` 或 `character_and_style`，可选 `fidelity`（0–1）。Vibe 使用 `vibe` 并省略 `fidelity` 和 `cfg_rescale`。每次只选一种参考方式，不与图生图底图混用。

## 编辑图片

将同一个 `model` 和编辑提示词发送到 `POST /v1/images/edits`。JSON 用 `image_input` 或 `image_urls` 提供一张底图，multipart 用 `image[]`。底图支持 PNG、JPEG 和 WebP。`strength` 控制改动幅度（大于 0 且不超过 1），`noise` 范围 0–1。

局部重绘再加一张与底图同尺寸的黑白 PNG 蒙版，白色区域重绘。JSON 用 `mask` 或 `mask_url`，multipart 用 `mask`。

## 报价和取图

- 高级请求用相同的请求体，向对应路径加 `?estimate=1` 查询 `cost_rmb`。付费提交时用 `max_cost_rmb` 设置本次费用上限。
- 单张生成且不含蒙版或 Vibe、图片均为内联 Data URL 时，可用 `?estimate=1&reserve_quote=1`。收到 `quote_token` 后，在 `quote_expires_at` 前用同一个账户密钥和相同请求体提交，在请求头 `X-Image-Quote-Token` 传入此值。修改输入后重新报价。
- 异步任务保存 `task_id`，用原 iCodeEasy API Key 请求 `GET /v1/images/tasks/{task_id}`，等到 `completed` 后读取 `result_url` 或多图的 `result_urls`。同步请求使用 `?sync=1`，从 `data[].url` 取结果。
- 要直接接收 SSE，在 JSON 提交 `"stream": true`，或在 multipart 提交 `stream=true`。用 `curl --no-buffer` 等客户端读取，并保存事件中的 `task_id`。文生图有预览时，`preview` 帧的内联图在 `preview_url` 中，最终结果在 `done` 中。编辑流提供任务状态和最终结果。 断线后用 `GET /v1/images/tasks/{task_id}/events` 或轮询恢复原任务。初次提交超时且未取得任务 ID 时，先查用量记录，再决定是否重试。
- 用匿名 GET 下载最终图片到项目 `out/images/`，展示本地路径和实际型号。把长期有效的结果链接当作敏感信息处理。

详见 [模型 API 文档](https://icodeeasy.ai/docs/model-nai-diffusion-4-5-curated/?utm_source=icodeeasy_skills&utm_medium=owned)。

仅在用户明确要求 Pixel Snap 或像素网格校正时，用 Node.js 运行[本地脚本](../icodeeasy-image-generations/scripts/pixel_snap.mjs)，按[使用说明](../icodeeasy-image-generations/SKILL.md#pixel-snap)把现有或已下载的静态 PNG、JPEG 或 WebP 另存为新 PNG。保留原图，勿重复提交生图请求。

[四款 NovelAI 的差异与估价示例](https://icodeeasy.ai/docs/novelai/?utm_source=icodeeasy_skills&utm_medium=owned) · [查看价格](https://icodeeasy.ai/models/nai-diffusion-4-5-curated/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [在线试用](https://icodeeasy.ai/models/nai-diffusion-4-5-curated/?utm_source=icodeeasy_skills&utm_medium=owned#playground)
