# 3D 后处理与动画

从项目目录运行 [3D 任务脚本](../scripts/model3d_task.py)。先在 `operations` 响应的 `data` 里核对操作 ID 和 `price_rmb`。Tripo 绑骨单独用 `rigging` 查看 `check_available`、`rig_available` 和 `price_rmb`。这两个命令只查询，不创建任务。

除文生动作和 Tripo 动画外，模型来源三选一。

- `source_task_id` 引用本账户已完成、输出格式相符的 3D 任务。
- `model_url` 使用公开 HTTPS 直链，路径包含正确的文件扩展名。Tripo 绑骨及检查的 GLB 直链文件最多 150 MB。
- `asset_id` 引用本账户上传的临时 GLB，仅限接受 GLB 的操作。需要上传本地 GLB v2 时，先用 `upload ./model.glb --dry-run` 检查文件大小和文件头。文件上限 10 MiB，资源必须内嵌。用户授权上传后，换成 `--confirm-upload`，保存返回的 `id` 并在 `expires_at` 之前使用。

## 请求示例

把下面的 JSON 保存为 `./out/models/operation.json`，替换示例文件地址。

```json
{"operation":"hy-3d-retopology","model_url":"https://example.com/model.glb","options":{"face_level":"low","polygon_type":"triangle"}}
```

```bash
python3 /absolute/path/to/icodeeasy-3d-generations/scripts/model3d_task.py run \
  --request ./out/models/operation.json --dry-run
```

先离线检查。预检不能判断远端文件内容、任务归属或可用性。付费操作获得授权后，用 `--confirm-paid --idempotency-key "$task_key"` 替换 `--dry-run`，幂等键与恢复步骤见[共享指南](../SKILL.md)。免费绑骨检查只使用 `--confirm-check` 和幂等键。任务完成后读取 `asset_url` 或用 `download TASK_ID --output PATH` 保存主结果，按 `asset_format` 选择扩展名。若有多个文件，逐项检查 `assets` 的 `format` 与 `url`，下载签名链接时不要携带 API Key。

## Tripo 绑骨和动画

脚本将以下两种 `operation` 转到专用接口，发送前自动去掉这个选择字段。

1. `{"operation":"tripo-3d-rigging-check","source_task_id":"3d_model"}` 免费检查 GLB，返回 `riggable` 和可选的建议 `rig_type`。检查没有输出文件，省略 `--output`。
2. 确认 `riggable: true` 后，用原始 GLB 来源提交 `{"operation":"tripo-3d-rigging","source_task_id":"3d_model","rig_type":"biped","spec":"unity","out_format":"glb"}`。三个配置字段在顶层。`rig_type` 可选 `biped`、`quadruped`、`hexapod`、`octopod`、`avian`、`serpentine`、`aquatic`、`others`。`spec` 可选 `tripo`、`mixamo`、`actorcore`、`unity`、`unreal`、`vrm`。`out_format` 选 `glb` 或 `fbx`。

需要动画时，改用已完成的 Tripo 绑骨任务 ID，例如 `{"operation":"tripo-3d-animation","source_task_id":"3d_rigged","options":{"animation":"preset:walk","out_format":"glb"}}`。一次选一个预设，例如 `preset:idle`、`preset:walk`、`preset:run` 或 `preset:jump`。输出支持 GLB 或 FBX。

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
