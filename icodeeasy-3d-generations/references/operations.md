# 3D 后处理与动画

从项目目录运行 [3D 任务脚本](../scripts/model3d_task.py)。先在 `operations` 响应的 `data` 里核对操作 ID 和 `price_rmb`。Tripo 绑骨单独用 `rigging` 查看 `check_available`、`rig_available` 和 `price_rmb`。这两个命令只查询，不创建任务。

除文生动作和 Tripo 动画外，模型来源三选一。

- `source_task_id` 引用本账户已完成的 3D 任务。普通后处理优先使用符合要求的独立主件，否则从同一任务中选择其他合格的完整模型。`keep_uv: true` 时请选保留 UV 的模型。Tripo 绑骨和检查要求任务主件为 GLB。
- `model_url` 使用公开 HTTPS 直链，路径包含正确的文件扩展名。若要指定某件成品，请选符合目标操作要求、可独立使用的文件。Tripo 绑骨及检查的 GLB 直链文件建议不超过 150 MB。
- `asset_id` 引用本账户上传的临时 GLB，仅限接受 GLB 的操作。只要有可用的绑骨、免费检查或支持 GLB 上传的后处理操作，就可以尝试上传。

`assets` 中标有 `auxiliary: true` 的文件是可下载的附件，不作为主件或自动处理来源。标有 `partial: true` 的文件是单个拆件。`source_task_id` 不会自动用该片代替整个模型。若只想处理其中一片，确认该片格式兼容且能独立使用，再把该条目的有效 `url` 填入 `model_url`。若任务只提供分散的部件，处理整个模型前请先下载所有部件，在本地组装后提供完整文件。

若 glTF 或 OBJ 标有 `requires_sidecars: true`，请勿单独转发其链接。旧任务可能缺少此标记，请同时核对文件本身的引用。没有可用独立件时，`source_task_id` 可能返回 `400 invalid_operation_request`。可先在本地合并资源，改用目标操作支持的完整模型。遇到 `503 operation_unavailable`，请稍后重新核对操作和源任务。

## 上传与过期

本地 GLB v2 先用 `upload ./model.glb --dry-run` 检查容器、场景、网格、缓冲区范围和数据。文件上限 10 MiB，资源必须内嵌。请使用带有可读取三角网格的 GLB。仅含 Draco 压缩数据且未提供普通几何数据作为后备的模型暂时无法校验，请先导出未压缩的 GLB。用户授权上传后，换成 `--confirm-upload`，保存返回的 `id` 并在 `expires_at` 之前使用。上传只创建临时资源，不会自动购买处理任务。

- `400 invalid_glb` 请检查模型及内嵌资源，`413 asset_too_large` 请将文件缩小到 10 MiB 以内，`429 rigging_upload_busy` 请稍后重试上传。
- `404 asset_not_found` 表示上传资源不存在或已过期。若原任务可能已提交，先按原键 `lookup` 或原 ID `poll`，不必重新上传。确认要创建新任务时再重传，使用新 `asset_id` 和新的幂等键。不要将新资源配给已有订单的原键。

## 请求示例

把下面的 JSON 保存为 `./out/models/operation.json`，替换示例文件地址。

```json
{"operation":"hy-3d-retopology","model_url":"https://example.com/model.glb","options":{"face_level":"low","polygon_type":"triangle"}}
```

```bash
python3 /absolute/path/to/icodeeasy-3d-generations/scripts/model3d_task.py run \
  --request ./out/models/operation.json --dry-run
```

先离线检查。预检不能判断远端文件内容、任务归属或可用性。按示例大小写只写一次每个字段，未设置的选项请省略，避免传 `null`。按[共享指南](../SKILL.md)为每个新任务生成并保存唯一的 `task_key`。付费操作将 `max_price_rmb` 设为已获授权的正数报价上限，用 `--confirm-paid --max-price-rmb "$max_price_rmb" --idempotency-key "$task_key"` 替换 `--dry-run`。遇到 HTTP `409 price_changed`，若此前有未确认的提交，先查原键。确认未受理后，再用 `operations` 或 `rigging` 查价并取得授权。

提交结果不确定且没有任务 ID 时，先用 `lookup --idempotency-key "$task_key"` 查询原键，勿重发。已有 ID 时用 `poll TASK_ID --wait` 查询。若显示 `failed` 或 `submission_unknown`，保留原键和任务 ID，按共享指南处理。

## 保存处理结果

不确定输出格式时，运行 `run` 先省略 `--output`。主件由 `asset_url` 指定，不能按 `assets` 的排列顺序猜测。状态为 `completed` 且有 `asset_url` 时，用 `download TASK_ID --output PATH` 保存主文件，扩展名与实际 `asset_format` 一致。新建任务时若已知格式，可直接用 `run --output PATH`。已有任务请用 `download`，避免重复购买。两种命令均从同一任务的 `assets` 中获取其余部件及引用文件，不跟随模型内的网址，不下载无关的备选格式或预览图。访问签名链接时不要携带 API Key。

**拆件结果** 先在 `assets` 中找到 `url` 与 `asset_url` 一致的条目。

- 主件是完整模型时，脚本只保存主件及其引用的配套文件。
- 主件标有 `partial: true` 时，脚本还会保存其余同格式、标有 `partial: true` 且未标为 `auxiliary: true` 的部件，以及每片引用的配套文件。共用文件只取一次。例如一套 FBX 拆件可用 `download TASK_ID --output ./out/models/TASK_ID/first.fbx` 保存。`output` 指向 `asset_url` 对应的那一片，`sidecars` 列出其他部件和配套文件的绝对路径。请一起交付这些文件。

为每个任务选择独立的保存目录。例如 `download TASK_ID --output ./out/models/TASK_ID/cup.obj` 会自动保存 OBJ 引用的 MTL 和材质引用的 PNG、JPEG 或 WebP 贴图。其他部件和配套文件与主文件同目录，保留原名和大小写。主文件名请避开其他部件的文件名。缺件、文件名有歧义、下载中断或配套文件与既有内容冲突时，请用原任务 ID 到空目录重试下载。即便内容相同，大小写不同的旧文件也可能在其他系统上丢失引用。一直缺件时，联系支持，不要重复购买。`--overwrite` 只授权替换主文件。

- 请求 OBJ 时也可能收到含 OBJ 的 ZIP，按 `.zip` 保存后解压。不要直接将压缩包改名为 `.obj`。
- 请求 GLTF 时也可能收到 GLB，按 `.glb` 保存。若返回 `.gltf`，脚本自动保存它引用的独立 `.bin` 和贴图文件。
- 3MF 和 USDZ 本身使用 ZIP 容器，仍分别保存为 `.3mf`、`.usdz`。

## Tripo 绑骨和动画

脚本将以下两种 `operation` 转到专用接口，发送前自动去掉这个选择字段。两者各用独立的幂等键。请求体最多 32 KiB。发起检查不会自动购买绑骨，也不会阻止另一次付费请求。收到 `400 invalid_rigging_request` 时，根据提示核对来源和顶层参数。

- **付费绑骨**  在 `rig_available: true` 且获得授权后，可直接用原始 GLB 来源提交 `{"operation":"tripo-3d-rigging","source_task_id":"3d_model","rig_type":"biped","spec":"unity","out_format":"glb"}`。三个配置字段在顶层。省略时依次默认 `biped`、`tripo`、`glb`。若要采用检查推荐的骨骼类型，请明确传入 `rig_type`。`rig_type` 可选 `biped`、`quadruped`、`hexapod`、`octopod`、`avian`、`serpentine`、`aquatic`、`others`。`spec` 可选 `tripo`、`mixamo`、`actorcore`、`unity`、`unreal`、`vrm`。`out_format` 选 `glb` 或 `fbx`。
- **免费检查（可选）**  在 `check_available: true` 时，可先用 `{"operation":"tripo-3d-rigging-check","source_task_id":"3d_model"}` 查询兼容性。使用 `--confirm-check --idempotency-key "$task_key"`，省略限价和 `--output`。检查只返回 `riggable` 和可选的建议 `rig_type`。若为 `false`，先修改或更换模型。检查只接受一个模型来源，省略 `rig_type`、`spec` 和 `out_format`。检查任务没有 GLB，不能将检查任务 ID 用作绑骨来源。

`check_available: true` 表示服务开放。每个账户同时最多运行 1 个免费检查，滚动 1 分钟最多新建 5 个。原键同请求重放不占新名额。遇到 `429 rigging_check_busy` 时，若有检查在途，先查询原任务。若达到分钟上限，等 60 秒再试。

检查仍在处理中时，先等结论。约 5 分钟后仍无有效结论，后台下次处理时可能返回 `failed` 和 `rigging_check_failed`。这表示没有结论，与 `riggable: false` 含义不同。确认检查失败后，可用新键再做免费检查。若任务状态为 `submission_unknown`，保留任务号并联系支持。

需要动画时，改用已完成的 Tripo 绑骨任务 ID，例如 `{"operation":"tripo-3d-animation","source_task_id":"3d_rigged","options":{"animation":"preset:walk","out_format":"glb"}}`。一次选一个预设，例如 `preset:idle`、`preset:walk`、`preset:run` 或 `preset:jump`。输出支持 GLB 或 FBX。若返回 HTTP `409 animation_source_unavailable`，先核对原绑骨任务或联系支持，避免重复付费绑骨。

## 其他操作

`prompt` 与 `image_url` 在请求顶层，图片使用公开 HTTPS 地址。表内其余参数均放入 `options`。下表中的操作 JSON 不超过 96 KiB，每条 `model_url` 或 `image_url` 最多 8192 字节。

| operation | 输入格式 | 参数 |
| --- | --- | --- |
| `tripo-3d-format` | GLB、GLTF、FBX、OBJ、STL | `format` 必填，可选 GLTF、FBX、USDZ、OBJ、STL、3MF |
| `tripo-3d-texture` | GLB、GLTF、FBX、OBJ、STL | 至少传 `prompt`（最多 4096 字符）或 `image_url` 之一，两者都有时图片控制风格 |
| `tripo-3d-smartsegment` | GLB | 可用 `prompt` 指定要拆分的部件，最多 4096 字符 |
| `hy-3d-component` | FBX | 自动拆分部件 |
| `hy-3d-format` | GLB、FBX、ZIP | `format` 必填，可选 GLB、FBX、OBJ、STL、USDZ、MP4、GIF |
| `hy-3d-motion` | 只传文字，无模型来源 | `prompt` 必填，最多 128 字符，可设整数 `duration` 为 1–12 秒，输出 FBX |
| `hy-3d-retopology` | GLB、FBX、OBJ | `face_level` 可选 `low`、`medium`、`high`，`polygon_type` 可选 `triangle`、`quadrilateral` |
| `hy-3d-rigging` | GLB、FBX | `motion_type` 可选 1–48 的整数 |
| `hy-3d-texture` | GLB、OBJ | 必填 `image_url`，可设布尔值 `pbr` 与 `keep_uv` |
| `hy-3d-uv` | GLB、FBX、OBJ | 展开 UV |
