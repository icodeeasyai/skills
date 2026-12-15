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

实际生成前先用 `models` 核对可用模式，再用 `quote --request ./out/models/cup.json --image-file ./cup.png` 查询同一组参数的报价。用户授权付费生成后，将 `--dry-run` 替换为 `--confirm-paid --idempotency-key "$task_key"`，按共享指南为新任务生成唯一键。保留请求、原图、幂等键和任务 ID，超时后继续查询同一任务。

[查看价格](https://icodeeasy.ai/models/hy-3d-3-0/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [API 参数](https://icodeeasy.ai/docs/hy-3d-3-0/?utm_source=icodeeasy_skills&utm_medium=owned)
