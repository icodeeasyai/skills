---
name: tripo-h3-5-icodeeasy
description: Generate GLB models with Tripo H3.5 (tripo-h3.5) on iCodeEasy from text, one reference image, or multiple views. Use when Tripo H3.5 is requested or invoking $tripo-h3-5-icodeeasy.
---

# Tripo H3.5

发送请求时固定使用模型 ID `tripo-h3.5`。同时安装 `icodeeasy-3d-generations`，使用它的 [3D 任务脚本](../icodeeasy-3d-generations/scripts/model3d_task.py) 与 [认证、报价和任务恢复说明](../icodeeasy-3d-generations/SKILL.md)。将脚本路径解析为绝对路径，从用户的项目目录运行。

## 输入与输出

每次选择一种输入。文字用 `prompt`，公网单图用 `image_url`。本地 PNG 或 JPEG 用 `--image-file`，请求 JSON 中省略其他输入字段，报价、预检和生成均传入同一张图片。多视图用 `image_views`，包含 `front` 和 `left`、`right`、`back` 中至少一项，每个值是同一物体对应视角的公网 HTTPS 图片地址。参考图宽、高均须在 256–5000 像素之间。

输出为三角面 GLB，默认 `texture: false`。请求不支持 `quad` 或 FBX。以下选项放在 `options` 中。

- `geometry_quality` 可选 `standard` 或 `detailed`。`face_limit` 最小为 500，标准上限 2000000，详细上限 5000000，建议至少 20000。省略时由模型选择。
- `upscale: true` 仅用于单图或多视图，在生成前放大参考图。`enable_image_autofix: true` 仅用于单图。
- `texture_quality` 可选 `standard`、`detailed` 或 `extreme`。此选项和 `pbr: true` 都要求 `texture: true`。
- 需要独立编辑各部件时，开启 `generate_parts: true`，同时设置 `texture: false` 并关闭 PBR。

## 预检与生成

创建 `./out/models/`，把以下范例保存为 `./out/models/tripo-h3-5.json`，再将场景改为用户所需内容。

```json
{"model":"tripo-h3.5","prompt":"一把有弯曲把手的圆形陶瓷茶壶","texture":false,"options":{"face_limit":20000}}
```

多视图可使用以下请求结构。替换其中的图片地址。

```json
{"model":"tripo-h3.5","image_views":{"front":"https://example.com/teapot-front.png","left":"https://example.com/teapot-left.png"},"texture":false,"options":{"geometry_quality":"detailed","upscale":true}}
```

```bash
python3 /absolute/path/to/icodeeasy-3d-generations/scripts/model3d_task.py run \
  --request ./out/models/tripo-h3-5.json --dry-run --output ./out/models/tripo-h3-5.glb
python3 /absolute/path/to/icodeeasy-3d-generations/scripts/model3d_task.py quote \
  --request ./out/models/tripo-h3-5.json
```

`--dry-run` 离线检查输入形状和提交内容。

用户授权后，按共享指南生成并保存新任务的唯一 `task_key`，将 `max_price_rmb` 设为获批的正数报价上限。用 `--confirm-paid --max-price-rmb "$max_price_rmb" --idempotency-key "$task_key"` 替换 `--dry-run`。遇到 HTTP `409 price_changed`，若此前提交结果未明，先查原键。确认未受理后，再重新报价并取得授权。

提交结果不确定且未收到 ID 时，用 `lookup --idempotency-key "$task_key"` 只读查询，勿重发。已有 ID 时用 `poll TASK_ID --wait` 查询，确认 `completed` 后可用 `download TASK_ID --output PATH` 恢复下载。若 `503` 回包中的 `task.status` 为 `completed`，说明已结算，至少等 5 秒再查该任务，勿重购。交付实际型号和本地文件绝对路径。

[查看价格](https://icodeeasy.ai/models/tripo-h3-5/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [API 参数](https://icodeeasy.ai/docs/tripo-h3-5/?utm_source=icodeeasy_skills&utm_medium=owned)
