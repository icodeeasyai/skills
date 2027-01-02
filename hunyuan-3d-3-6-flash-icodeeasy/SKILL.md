---
name: hunyuan-3d-3-6-flash-icodeeasy
description: Use when generating textured or geometry-only GLB models from text, one image or multiple views with Hunyuan 3D 3.6 Flash (hy-3d-3.6-flash) on iCodeEasy or invoking $hunyuan-3d-3-6-flash-icodeeasy.
---

# 混元 3D 3.6 Flash

此入口固定使用 `hy-3d-3.6-flash`。先读[认证、报价与任务恢复](../icodeeasy-3d-generations/SKILL.md)，将[共享 3D 脚本](../icodeeasy-3d-generations/scripts/model3d_task.py)解析为安装后的绝对路径，从用户项目目录执行。用 `models` 核对模型和输入模式是否可用。

## 选择生成方式

两种模式都传 `texture: false`，用 `options.generate_type` 选择是否带纹理。下表按每次生成计价，实际金额用 `quote` 确认。

| generate_type | GLB 内容 | 文字 | 单图或多视图 |
| --- | --- | --- | --- |
| `Normal`（默认） | 带 4K 纹理的模型 | ¥3.168 | ¥2.64 |
| `Geometry` | 只有几何体的白模 | ¥1.584 | ¥1.056 |

`options.face_count` 为 1000–2000000 的整数，默认 2000000，调整面数不加价。仅支持这两个选项。

每次只选一种输入。文字用 `prompt`，单图用 `image_url` 或 `image_base64`。本地 PNG/JPEG 可用 `--image-file ./reference.png`，同时从 JSON 中删除所有输入字段，报价、预检和生成时传入同一文件。

多视图用 `image_views`，提供同一物体的 2–8 张图片。`front` 必填，另选 `left`、`right`、`back`、`top`、`bottom`、`left_front`、`right_front`。左右前视角为 45°。每个值填公开可访问的 HTTPS 图片地址。

图片宽高各为 128–5000 像素。公网 URL 图片每张最多 8 MiB。本地或 Base64 图片超过 8 MiB 时服务端会重新编码，最长边最多 1536 像素。

## 预检与报价

先创建 `./out/models/`，将以下任一请求保存为 `./out/models/hy-3d-3-6-flash.json`。多视图示例请先换成自己的图片地址。

```json
{"model":"hy-3d-3.6-flash","prompt":"蓝釉陶瓷茶壶，弯曲把手，清晰的壶嘴","texture":false,"options":{"generate_type":"Normal"}}
```

```json
{"model":"hy-3d-3.6-flash","image_views":{"front":"https://example.com/front.png","left_front":"https://example.com/left-front.png"},"texture":false,"options":{"generate_type":"Geometry","face_count":100000}}
```

```bash
python3 /absolute/path/to/icodeeasy-3d-generations/scripts/model3d_task.py run \
  --request ./out/models/hy-3d-3-6-flash.json --dry-run --output ./out/models/hy-3d-3-6-flash.glb
python3 /absolute/path/to/icodeeasy-3d-generations/scripts/model3d_task.py quote \
  --request ./out/models/hy-3d-3-6-flash.json
```

`--dry-run` 离线检查请求，`quote` 联网查价。用户授权后，按共享指南生成并保存本次购买的唯一 `task_key`，将 `max_price_rmb` 设为获批的正数报价上限。限价保留报价的所有小数位，例如 `3.168`。用 `--confirm-paid --max-price-rmb "$max_price_rmb" --idempotency-key "$task_key"` 替换 `--dry-run`。遇到 HTTP `409 price_changed`，确认原订单未受理后再重新报价并取得授权。

提交结果不确定且未收到 ID 时，用 `lookup --idempotency-key "$task_key"` 只读查询，勿重发。已有 ID 时用 `poll TASK_ID --wait` 查询，确认 `completed` 后可用 `download TASK_ID --output PATH` 恢复下载。若 `503` 回包中的 `task.status` 为 `completed`，说明已结算，等待至少 5 秒再查该任务。若 `error.retry_after` 更长，按该秒数等待，勿重购。交付实际型号、生成方式、已返回的费用和本地文件绝对路径。

[查看价格](https://icodeeasy.ai/models/hy-3d-3-6-flash/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [API 参数](https://icodeeasy.ai/docs/hy-3d-3-6-flash/?utm_source=icodeeasy_skills&utm_medium=owned)
