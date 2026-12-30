---
name: tripo-p2-icodeeasy
description: Use when generating 3D models with Tripo P2 (tripo-p2) on iCodeEasy or invoking $tripo-p2-icodeeasy.
---

# Tripo P2

此入口固定使用 `tripo-p2`。使用 [共享 3D 脚本](../icodeeasy-3d-generations/scripts/model3d_task.py)，并读取 [认证、报价与任务恢复](../icodeeasy-3d-generations/SKILL.md)。将脚本路径解析为安装后的绝对路径，从用户项目目录执行。

支持文字、单图及 2–4 张多视图。默认 `texture: false`，需要纹理时设为 `true`。多视图使用 `image_views` 对象，`front` 必填，另选 `left`、`right`、`back`，每个值为公网 HTTPS 图片地址。

选项放入 `options`。`face_limit` 为 500–50000。`delight: true` 要求单图或多视图输入，同时设置 `texture: true`。`quad: true` 输出 FBX，并将面数上限降至 25000，此时将输出文件名改为 `.fbx`。普通结果保存为 GLB。

上传或 Base64 图片超过 10 MiB 时服务端会重新编码，最长边最多 1536 像素。

先创建 `./out/models/`，将生成请求保存为 `./out/models/tripo-p2.json`。每次选择一种输入，文字用 `prompt`，公网单图用 `image_url`。

```json
{"model":"tripo-p2","prompt":"圆润的陶瓷茶壶，弯曲把手，清晰的壶嘴","texture":false,"options":{"face_limit":10000}}
```

```bash
python3 /absolute/path/to/icodeeasy-3d-generations/scripts/model3d_task.py quote \
  --request ./out/models/tripo-p2.json
python3 /absolute/path/to/icodeeasy-3d-generations/scripts/model3d_task.py run \
  --request ./out/models/tripo-p2.json --dry-run --output ./out/models/tripo-p2.glb
```

本地 PNG/JPEG 用 `--image-file ./reference.png`，同时从 JSON 中删除其他输入字段，在报价、预检和生成时使用同一图片。

用户授权后，按共享指南生成并保存新任务的唯一 `task_key`，将 `max_price_rmb` 设为获批的正数报价上限。用 `--confirm-paid --max-price-rmb "$max_price_rmb" --idempotency-key "$task_key"` 替换 `--dry-run`。遇到 HTTP `409 price_changed`，若此前提交结果未明，先查原键。确认未受理后，再重新报价并取得授权。

提交结果不确定且未收到 ID 时，用 `lookup --idempotency-key "$task_key"` 只读查询，勿重发。已有 ID 时用 `poll TASK_ID --wait` 查询，确认 `completed` 后可用 `download TASK_ID --output PATH` 恢复下载。若 `503` 回包中的 `task.status` 为 `completed`，说明已结算，至少等 5 秒再查该任务，勿重购。交付实际型号和本地文件绝对路径。

[查看价格](https://icodeeasy.ai/models/tripo-p2/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [API 参数](https://icodeeasy.ai/docs/tripo-p2/?utm_source=icodeeasy_skills&utm_medium=owned)
