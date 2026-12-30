---
name: icodeeasy-3d-generations
description: Use for iCodeEasy 3D model discovery, quotes, task recovery, Tripo or Hunyuan rigging, animation, texture, segmentation, UVs, retopology and file conversion, or when invoking $icodeeasy-3d-generations.
---

# iCodeEasy 3D Generations

使用 [3D 任务脚本](scripts/model3d_task.py) 查询模型、报价、生成并下载 3D 文件。将脚本路径解析为绝对路径，从用户项目目录执行。用 `models` 核对用户指定的模型 ID 与可用参数。

认证依次读取 `ICODEEASY_API_KEY`、`OPENAI_API_KEY`、`ANTHROPIC_AUTH_TOKEN`。使用账户 API Key，模型专用 Key 会返回 `403`。默认 API 为 `https://api.icodeeasy.ai`，备用域名为 `https://jp.icodeeasy.ai`、`https://us.icodeeasy.ai`、`https://sg.icodeeasy.ai` 和 `https://hk.icodeeasy.ai`。不要输出或写入密钥。

## 选择输入与报价

先运行 `models`，从响应的 `data` 查询当前模型与输入模式。JSON 生成请求包含 `model`。除下方的草图模式外，从 `prompt`、`image_url`、`image_base64`、`image_views` 中选择一种输入。文字最多 1024 个 Unicode 字符，图片 URL 使用公开可访问的 HTTPS 地址。

先创建 `./out/models/`，把请求保存到其中的 JSON 文件。`--request -` 也可从标准输入读取。`--image-file` 会读取本地 PNG/JPEG，使用它时省略 JSON 中的图片字段。除草图模式外也省略 `prompt`。未设置的字段请省略。重复字段和显式 `null` 会被拒绝，空的生成 `options: {}` 按省略处理。每条图片 URL 最多 8192 字节。不含 `image_base64` 的生成请求整体最多 64 KiB，含多视图的 JSON 字段名和标点。

本地或 Base64 图片解码后最多 60 MiB、4000 万像素。混元要求宽高各为 128–5000 像素，Tripo H3.1/H3.5 为 256–5000 像素。超过混元 8 MiB 或 Tripo 10 MiB 时，按服务端将长边缩至最多 1536 像素后的尺寸预检。Tripo P1/P2 不套用 H 系列的边长限制。脚本只检查本地和内嵌图片的文件结构与尺寸，无法预检远端图片内容。

[混元 3D 3.0](../hunyuan-3d-3-0-icodeeasy/SKILL.md) 的 `options.generate_type` 为 `Sketch` 时，需要一张草图，任选 `image_url`、`image_base64` 或 `--image-file`。可以保留文字提示词 `prompt`，报价模式为 `image`。使用本地草图时，报价、预检和生成都传入相同的 `--image-file`。

```bash
python3 /absolute/path/to/icodeeasy-3d-generations/scripts/model3d_task.py models
python3 /absolute/path/to/icodeeasy-3d-generations/scripts/model3d_task.py quote \
  --request ./out/models/request.json
python3 /absolute/path/to/icodeeasy-3d-generations/scripts/model3d_task.py run \
  --request ./out/models/request.json --dry-run
```

`quote` 从同一生成请求推导 `mode`，携带相同的 `model`、`texture` 和 `options`。读取实际 `price_rmb`，查询报价不会创建任务。`--dry-run` 可离线预检，无需密钥。

## 已有模型的后处理和动画

需要转换格式、贴图、拆件、绑骨、重拓扑或生成动作时，先读[操作参数和示例](references/operations.md)。用 `operations` 查看可用操作和单次报价，用 `rigging` 查询 Tripo 绑骨与免费检查的可用性。后处理请求指定 `operation`，省略生成请求中的 `model`。付费绑骨可直接提交，免费检查可选。

## 付费创建

先取得用户对本次请求和报价的授权。付费的 `create` 和 `run` 都需要 `--confirm-paid`，可用 `--max-price-rmb` 将用户批准的正数报价上限（人民币元）作为 `X-Max-Price-RMB` 请求头发送。金额用十进制数字表示，如 `1.50`，脚本原样发送该金额。请完整拼写所有参数，缩写如 `--confirm-p` 无效。此上限约束新任务创建时的报价。最终费用以任务返回的 `cost_rmb` 为准。

每次新建任务只生成一次幂等键，连同请求文件、原图一起保留。键使用 1–128 个可打印 ASCII 字符，首尾不加空格，建议用 UUID。只在省略 `--idempotency-key` 时，`create` 和 `run` 才会自动生成并在提交前输出键。显式传入空串或全空格会被拒绝。

以下示例适用于输出 GLB 的新任务。先把 `max_price_rmb` 设为用户批准的金额。每个新任务用独立的请求文件和幂等键文件。示例用 `set -C` 防止覆盖已有键，若文件已存在请先恢复原任务。

```bash
(
  set -C
  python3 -c 'import uuid; print(uuid.uuid4())' > ./out/models/request.idempotency
) &&
task_key=$(cat ./out/models/request.idempotency) &&
python3 /absolute/path/to/icodeeasy-3d-generations/scripts/model3d_task.py run \
  --request ./out/models/request.json --confirm-paid \
  --max-price-rmb "${max_price_rmb:?}" --idempotency-key "$task_key" \
  --output ./out/models/model.glb
```

`run` 创建一次并等待同一任务，可用 `--interval 5 --max-wait 900` 调整等待时间。只创建时用 `create`，省略 `--output`。收到任务后记录顶层 `id`。

- HTTP `409 price_changed` 表示当前报价高于上限。重新用 `quote`、`operations` 或 `rigging` 查价，获得用户对新报价的授权后再提交。不要自动提高或移除限价。确认原请求未受理后，沿用原键和输入，仅更新获批金额。
- HTTP `409 idempotency_conflict` 表示同一键已用于其他输入。用原键查询已有任务，核对原请求，不要换键重发。
- 首次创建收到 HTTP `503` 且 `error.code` 为 `authentication_unavailable`、`generation_unavailable`、`operation_unavailable`、`rigging_unavailable` 或 `asset_storage_unavailable` 时，本次请求未受理。等待服务恢复后重新核对报价。HTTP `408` 或其他 `5xx` 按提交结果未知处理。

## 恢复原任务

**未收到任务 ID** 时，如果创建超时、断网或结果不确定，用同一账户查询原 `task_key`。以下示例沿用上方的键文件。如果由脚本自动生成键，改用提交前输出的 `idempotency_key`。不要重新生成键或重复提交。

```bash
task_key=$(cat ./out/models/request.idempotency) &&
python3 /absolute/path/to/icodeeasy-3d-generations/scripts/model3d_task.py lookup \
  --idempotency-key "$task_key"
```

`lookup` 只读调用 `POST /v1/3d/tasks/lookup`，用 `Idempotency-Key` 请求头传原键，JSON 请求体为 `{}`。加 `--dry-run` 只离线预览请求。若返回 `404`，只能说明暂时未找到。稍后继续查原键，仍未找到或无法查询时联系支持。

**已有任务 ID** 时，用实际 ID 替换 `TASK_ID`。`poll TASK_ID` 查询一次，`--wait` 持续等待。轮询超时或暂时查不到时，稍后继续查原任务。

```bash
python3 /absolute/path/to/icodeeasy-3d-generations/scripts/model3d_task.py poll TASK_ID --wait
```

| 状态 | 下一步 |
| --- | --- |
| `queued`、`processing` | 继续轮询原任务。 |
| `completed` | 有 `asset_url` 时下载主文件及所引用的配套文件。免费绑骨检查只读取 `riggable` 等结果。 |
| `failed` | 任务失败。保留错误和任务信息，查明原因后再决定是否新建任务。 |
| `submission_unknown` | 提交、结算或文件交付待核对。保留任务 ID、原键和 `error.code`，联系支持，核对前不要新建任务。 |

`artifact_invalid` 表示文件未通过校验，`artifact_format_mismatch` 表示格式与请求不符，`artifact_archive_failed` 表示文件保存失败。

## 下载与交付

以返回的 `asset_format` 选择文件扩展名。普通生成结果为 GLB，Tripo P2/H3.1 的 `quad: true` 结果为 FBX。多文件和打包结果见[后处理指南](references/operations.md)。

```bash
python3 /absolute/path/to/icodeeasy-3d-generations/scripts/model3d_task.py download TASK_ID \
  --output ./out/models/model.glb
```

请为每个任务使用独立目录。`run --output PATH` 和 `download TASK_ID --output PATH` 会把主文件保存为 `PATH`，并将分文件 glTF 或 OBJ 引用的数据、材质和贴图按原名放在同一目录。成功时，`output` 是主文件绝对路径，`sidecars` 列出配套文件的绝对路径。移动或交付时请一并保留这些文件，不要单独改名。缺件、重名冲突或校验失败时，脚本不会写入主文件。

脚本会核对格式、文件扩展名和常见格式的文件头，拒绝疑似 HTML 的内容。格式有误时核对任务结果和保存路径，避免把错误页或 ZIP 当成模型。下载中断或签名链接过期时，重跑原任务的 `download` 获取新链接。手动访问 `asset_url` 或 `preview_url` 时不要发送账户认证。文件已存在时选择新路径，用户授权覆盖主文件时才添加 `--overwrite`。同名配套文件仅在内容相同时复用，遇到冲突请改用空目录重新下载原任务。

交付时提供下载文件的本地绝对路径、实际型号和已返回的最终费用。仅在实际打开或渲染检查后描述模型的外观、拓扑或游戏可用性。

[3D 生成 API](https://icodeeasy.ai/docs/3d-generation/?utm_source=icodeeasy_skills&utm_medium=owned) · [3D 计费规格](https://icodeeasy.ai/pricing/?utm_source=icodeeasy_skills&utm_medium=owned)
