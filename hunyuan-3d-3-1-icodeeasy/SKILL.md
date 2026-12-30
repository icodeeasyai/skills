---
name: hunyuan-3d-3-1-icodeeasy
description: Use when generating 3D models with Hunyuan 3D 3.1 (hy-3d-3.1) on iCodeEasy or invoking $hunyuan-3d-3-1-icodeeasy.
---

# 混元 3D 3.1

此入口固定使用 `hy-3d-3.1`。使用 [共享 3D 脚本](../icodeeasy-3d-generations/scripts/model3d_task.py)，并读取 [认证、报价与任务恢复](../icodeeasy-3d-generations/SKILL.md)。将脚本路径解析为安装后的绝对路径，从用户项目目录执行。

支持文字、单图及 2–8 张多视图。先运行 `models`，仅在 `prices.image.untextured` 或 `prices.multiview.untextured` 为正数时使用相应图片模式。固定 `texture: false`。

多视图使用 `image_views` 对象，`front` 必填，另选 `left`、`right`、`back`、`top`、`bottom`、`left_front`、`right_front`。左右前视角为 45°，每个值为同一物体的公网 HTTPS 图片地址。

图片宽高各为 128–5000 像素。公网 URL 图片应最多 8 MiB，上传或 Base64 图片超过 8 MiB 时服务端会重新编码，最长边最多 1536 像素。

仅在 `models` 返回 `face_counts` 时添加 `options.face_count`，以返回值为准。文档列出的面数为 `50000`、`500000`、`1000000`、`1500000`，省略时默认 `500000`。改变面数后重新报价。

先创建 `./out/models/`，将生成请求保存为 `./out/models/hy-3d-3-1.json`。每次选择一种输入，文字用 `prompt`，公网单图用 `image_url`。

```json
{"model":"hy-3d-3.1","prompt":"圆润的陶瓷茶壶，弯曲把手，清晰的壶嘴","texture":false}
```

```bash
python3 /absolute/path/to/icodeeasy-3d-generations/scripts/model3d_task.py quote \
  --request ./out/models/hy-3d-3-1.json
python3 /absolute/path/to/icodeeasy-3d-generations/scripts/model3d_task.py run \
  --request ./out/models/hy-3d-3-1.json --dry-run --output ./out/models/hy-3d-3-1.glb
```

本地 PNG/JPEG 用 `--image-file ./reference.png`，同时从 JSON 中删除其他输入字段，在报价、预检和生成时使用同一图片。

用户授权后，按共享指南生成并保存新任务的唯一 `task_key`，将 `max_price_rmb` 设为获批的正数报价上限。用 `--confirm-paid --max-price-rmb "$max_price_rmb" --idempotency-key "$task_key"` 替换 `--dry-run`。遇到 HTTP `409 price_changed`，若此前提交结果未明，先查原键。确认未受理后，再重新报价并取得授权。

提交结果不确定且未收到 ID 时，用 `lookup --idempotency-key "$task_key"` 只读查询，勿重发。已有 ID 时用 `poll TASK_ID --wait` 查询，确认 `completed` 后可用 `download TASK_ID --output PATH` 恢复下载。若 `503` 回包中的 `task.status` 为 `completed`，说明已结算，至少等 5 秒再查该任务，勿重购。交付实际型号和本地文件绝对路径。

[查看价格](https://icodeeasy.ai/models/hy-3d-3-1/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [API 参数](https://icodeeasy.ai/docs/hy-3d-3-1/?utm_source=icodeeasy_skills&utm_medium=owned)
