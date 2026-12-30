# 3D 后处理与动画

从项目目录运行 [3D 任务脚本](../scripts/model3d_task.py)。先在 `operations` 响应的 `data` 里核对操作 ID 和 `price_rmb`。Tripo 绑骨单独用 `rigging` 查看 `check_available`、`rig_available` 和 `price_rmb`。这两个命令只查询，不创建任务。

除文生动作和 Tripo 动画外，模型来源三选一。

- `source_task_id` 引用本账户已完成、输出格式相符的 3D 任务。若 `assets` 中 glTF 或 OBJ 标有 `requires_sidecars: true`，该文件无法单独复用。任务中还有符合操作要求的独立文件时，服务会选用该文件。否则请先在本地合并资源，再提供该操作支持的完整模型。
- `model_url` 使用公开 HTTPS 直链，路径包含正确的文件扩展名。Tripo 绑骨及检查的 GLB 直链文件最多 150 MB。
- `asset_id` 引用本账户上传的临时 GLB，仅限接受 GLB 的操作。需要上传本地 GLB v2 时，先用 `upload ./model.glb --dry-run` 检查容器、场景、网格、缓冲区范围和数据。文件上限 10 MiB，资源必须内嵌。请使用带有可读取三角网格的 GLB。仅含 Draco 压缩数据且未提供普通几何数据作为后备的模型暂时无法校验，请先导出未压缩的 GLB。用户授权上传后，换成 `--confirm-upload`，保存返回的 `id` 并在 `expires_at` 之前使用。

## 请求示例

把下面的 JSON 保存为 `./out/models/operation.json`，替换示例文件地址。

```json
{"operation":"hy-3d-retopology","model_url":"https://example.com/model.glb","options":{"face_level":"low","polygon_type":"triangle"}}
```

```bash
python3 /absolute/path/to/icodeeasy-3d-generations/scripts/model3d_task.py run \
  --request ./out/models/operation.json --dry-run
```

先离线检查。预检不能判断远端文件内容、任务归属或可用性。按[共享指南](../SKILL.md)为每个新任务生成并保存唯一的 `task_key`。付费操作将 `max_price_rmb` 设为已获授权的正数报价上限，用 `--confirm-paid --max-price-rmb "$max_price_rmb" --idempotency-key "$task_key"` 替换 `--dry-run`。遇到 HTTP `409 price_changed`，重新用 `operations` 或 `rigging` 查价并取得授权。

提交结果不确定且没有任务 ID 时，先用 `lookup --idempotency-key "$task_key"` 查询原键，勿重发。已有 ID 时用 `poll TASK_ID --wait` 查询。若显示 `failed` 或 `submission_unknown`，保留原键和任务 ID，按共享指南处理。

## 保存处理结果

可能返回多个文件时，运行 `run` 先省略 `--output`。状态为 `completed` 且有 `asset_url` 时，用 `download TASK_ID --output PATH` 保存主文件，扩展名与实际 `asset_format` 一致。已知格式时也可直接用 `run --output PATH`。两种方式都只从同一任务的 `assets` 中下载主文件实际引用的配套文件，不跟随模型内的网址，不下载无关的备选格式或预览图。访问签名链接时不要携带 API Key。

为每个任务选择独立的保存目录。例如 `download TASK_ID --output ./out/models/TASK_ID/cup.obj` 会自动保存 OBJ 引用的 MTL 和材质引用的 PNG、JPEG 或 WebP 贴图。配套文件与主文件同目录，保留引用名和大小写。脚本返回 `output` 和 `sidecars` 路径列表。缺件、文件名有歧义、下载中断或配套文件与既有内容冲突时，保留任务 ID 到空目录重试下载。一直缺件时，联系支持，不要重复购买。`--overwrite` 只授权替换主文件。

- 请求 OBJ 时也可能收到含 OBJ 的 ZIP，按 `.zip` 保存后解压。不要直接将压缩包改名为 `.obj`。
- 请求 GLTF 时也可能收到 GLB，按 `.glb` 保存。若返回 `.gltf`，脚本自动保存它引用的独立 `.bin` 和贴图文件。
- 3MF 和 USDZ 本身使用 ZIP 容器，仍分别保存为 `.3mf`、`.usdz`。

## Tripo 绑骨和动画

脚本将以下两种 `operation` 转到专用接口，发送前自动去掉这个选择字段。两者各用独立的幂等键。

- **付费绑骨**  在 `rig_available: true` 且获得授权后，可直接用原始 GLB 来源提交 `{"operation":"tripo-3d-rigging","source_task_id":"3d_model","rig_type":"biped","spec":"unity","out_format":"glb"}`。三个配置字段在顶层。`rig_type` 可选 `biped`、`quadruped`、`hexapod`、`octopod`、`avian`、`serpentine`、`aquatic`、`others`。`spec` 可选 `tripo`、`mixamo`、`actorcore`、`unity`、`unreal`、`vrm`。`out_format` 选 `glb` 或 `fbx`。
- **免费检查（可选）**  在 `check_available: true` 时，可先用 `{"operation":"tripo-3d-rigging-check","source_task_id":"3d_model"}` 查询兼容性。使用 `--confirm-check --idempotency-key "$task_key"`，省略限价和 `--output`。检查只返回 `riggable` 和可选的建议 `rig_type`。若为 `false`，先修改或更换模型。检查任务没有 GLB，不能将检查任务 ID 用作绑骨来源。

需要动画时，改用已完成的 Tripo 绑骨任务 ID，例如 `{"operation":"tripo-3d-animation","source_task_id":"3d_rigged","options":{"animation":"preset:walk","out_format":"glb"}}`。一次选一个预设，例如 `preset:idle`、`preset:walk`、`preset:run` 或 `preset:jump`。输出支持 GLB 或 FBX。若返回 HTTP `409 animation_source_unavailable`，先核对原绑骨任务或联系支持，避免重复付费绑骨。

## 其他操作

`prompt` 与 `image_url` 在请求顶层，图片使用公开 HTTPS 地址。表内其余参数均放入 `options`。操作 JSON 不超过 96 KiB。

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
