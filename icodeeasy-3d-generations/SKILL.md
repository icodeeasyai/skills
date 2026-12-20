---
name: icodeeasy-3d-generations
description: Use for iCodeEasy 3D model discovery, quotes, task recovery, Tripo or Hunyuan rigging, animation, texture, segmentation, UVs, retopology and file conversion, or when invoking $icodeeasy-3d-generations.
---

# iCodeEasy 3D Generations

使用 [3D 任务脚本](scripts/model3d_task.py) 查询模型、报价、生成并下载 3D 文件。将脚本路径解析为绝对路径，从用户项目目录执行。用 `models` 核对用户指定的模型 ID 与可用参数。

认证依次读取 `ICODEEASY_API_KEY`、`OPENAI_API_KEY`、`ANTHROPIC_AUTH_TOKEN`。使用账户 API Key，模型专用 Key 会返回 `403`。默认 API 为 `https://api.icodeeasy.ai`，备用域名为 `https://jp.icodeeasy.ai`、`https://us.icodeeasy.ai`、`https://sg.icodeeasy.ai` 和 `https://hk.icodeeasy.ai`。不要输出或写入密钥。

## 选择输入与报价

先运行 `models`，从响应的 `data` 查询当前模型与输入模式。JSON 生成请求包含 `model`。除下方的草图模式外，从 `prompt`、`image_url`、`image_base64`、`image_views` 中选择一种输入。文字最多 1024 个 Unicode 字符，图片 URL 使用公开可访问的 HTTPS 地址。

先创建 `./out/models/`，把请求保存到其中的 JSON 文件。`--request -` 也可从标准输入读取。`--image-file` 会读取本地 PNG/JPEG，使用它时省略 JSON 中的图片字段。除草图模式外也省略 `prompt`。Base64 解码后的图片最多 60 MiB。完整图片和模型限制见对应官方文档。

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

需要转换格式、贴图、拆件、绑骨、重拓扑或生成动作时，先读[操作参数和示例](references/operations.md)。用 `operations` 查看可用操作和单次报价，用 `rigging` 查询 Tripo 绑骨与免费检查的可用性。后处理请求指定 `operation`，省略生成请求中的 `model`。使用同一脚本的 `create`、`run`、`poll` 和 `download`。

## 生成与恢复

用户明确要求生成 3D 模型时，可使用 `--confirm-paid` 提交付费任务。只查询能力、参数或价格时使用 `models`、`quote` 或离线预检。创建前生成并保留一个唯一幂等键，最长 128 字节。一个键对应一次预期生成。

```bash
mkdir -p ./out/models
task_key=$(python3 -c 'import uuid; print(uuid.uuid4())')
python3 /absolute/path/to/icodeeasy-3d-generations/scripts/model3d_task.py run \
  --request ./out/models/request.json --confirm-paid \
  --idempotency-key "$task_key" --output ./out/models/model.glb
```

`run` 创建一次并等待同一任务，可用 `--interval 5 --max-wait 900` 调整等待。需要稍后等待时用 `create`，保留创建响应顶层的 `id`。命令输出 JSON，记录任务 ID、幂等键与请求文件以便恢复。提交结果不确定时，用相同请求和相同幂等键重试。

```bash
python3 /absolute/path/to/icodeeasy-3d-generations/scripts/model3d_task.py poll TASK_ID --wait
python3 /absolute/path/to/icodeeasy-3d-generations/scripts/model3d_task.py download TASK_ID \
  --output ./out/models/model.glb
```

`poll TASK_ID` 单次读取状态，`--wait` 持续等待。`queued`、`processing` 继续等待，`completed` 后下载 `asset_url`，预览图可从 `preview_url` 获取。普通结果为 GLB，Tripo P2/H3.1 的 `quad: true` 结果为 FBX，输出文件使用对应扩展名。文件已存在时选择新路径，用户授权覆盖时才添加 `--overwrite`。

轮询超时、`404` 或下载失败后继续查询原任务。签名链接过期时重新查询获取新链接，下载签名资源时省略账户认证。`failed` 是确认失败，`submission_unknown` 需要人工核对。两者均保留任务信息，后者先核对再决定是否新建任务。

交付时提供下载文件的本地绝对路径、实际型号和已返回的最终费用。仅在实际打开或渲染检查后描述模型的外观、拓扑或游戏可用性。

[3D 生成 API](https://icodeeasy.ai/docs/3d-generation/?utm_source=icodeeasy_skills&utm_medium=owned) · [3D 计费规格](https://icodeeasy.ai/pricing/?utm_source=icodeeasy_skills&utm_medium=owned)
