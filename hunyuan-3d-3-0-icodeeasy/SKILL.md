---
name: hunyuan-3d-3-0-icodeeasy
description: Use for iCodeEasy Hunyuan 3D 3.0 (hy-3d-3.0) generation, including Sketch and LowPoly requests, or when invoking $hunyuan-3d-3-0-icodeeasy.
---

# 混元 3D 3.0

使用 `hy-3d-3.0` 和 `texture: false`，用 `options.generate_type` 选择生成模式。读取[共享 3D 指南](../icodeeasy-3d-generations/SKILL.md)中的认证、报价和恢复步骤。将[共享脚本](../icodeeasy-3d-generations/scripts/model3d_task.py)解析为安装后的绝对路径，从用户项目目录运行。

- `Normal`（默认，带纹理）、`Geometry`（白模）、`LowPoly`（低面数）每次接收文字、单图或多视图之一。多视图用 `image_views` 提供 2–4 个同一物体的公网 HTTPS 图片地址，必须含 `front`，另选 `left`、`back`、`right`。
- 仅在 `LowPoly` 下可用 `options.polygon_type`，可选 `triangle`（默认）或 `quadrilateral`。
- `Sketch` 需要一张草图，可附加 `prompt`。在 JSON 中使用 `image_url` 或 `image_base64`，也可以用 `--image-file` 指定本地 PNG/JPEG。报价使用 `image` 模式。

例如，把下列请求保存为 `./out/models/cup.json`，用用户提供的 `./cup.png` 作为草图。

```json
{"model":"hy-3d-3.0","texture":false,"options":{"generate_type":"Sketch"},"prompt":"蓝陶杯，圆形杯把"}
```

```bash
python3 /absolute/path/to/icodeeasy-3d-generations/scripts/model3d_task.py run \
  --request ./out/models/cup.json --image-file ./cup.png --dry-run --output ./out/models/cup.glb
```

实际生成前先用 `models` 核对可用模式，再用 `quote --request ./out/models/cup.json --image-file ./cup.png` 查询同一组参数的报价。保留原图。

用户授权后，按共享指南生成并保存新任务的唯一 `task_key`，将 `max_price_rmb` 设为获批的正数报价上限。用 `--confirm-paid --max-price-rmb "$max_price_rmb" --idempotency-key "$task_key"` 替换 `--dry-run`。遇到 HTTP `409 price_changed`，若此前提交结果未明，先查原键。确认未受理后，再重新报价并取得授权。

提交结果不确定且未收到 ID 时，用 `lookup --idempotency-key "$task_key"` 只读查询，勿重发。已有 ID 时用 `poll TASK_ID --wait` 查询，确认 `completed` 后可用 `download TASK_ID --output PATH` 恢复下载。若 `503` 回包中的 `task.status` 为 `completed`，说明已结算，至少等 5 秒再查该任务，勿重购。交付实际型号和本地文件绝对路径。

[查看价格](https://icodeeasy.ai/models/hy-3d-3-0/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [API 参数](https://icodeeasy.ai/docs/hy-3d-3-0/?utm_source=icodeeasy_skills&utm_medium=owned)
