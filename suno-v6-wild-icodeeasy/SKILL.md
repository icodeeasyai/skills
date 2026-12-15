---
name: suno-v6-wild-icodeeasy
description: Use when the user requests generating, resuming, or downloading music on iCodeEasy with the exact model Suno V6 Wild (v6-wild) or invokes $suno-v6-wild-icodeeasy.
---

# Suno V6 Wild via iCodeEasy

固定使用 `"model": "suno"` 和 `"version": "v6-wild"`。用 Bash、curl 和 jq 运行下方示例。将 iCodeEasy API Key 设为 `ICODEEASY_API_KEY`，仅在向 iCodeEasy 提交或查询时发送。只有用户要求生成时才提交付费任务，查询和下载可恢复已有任务。

## 准备请求

按用户选择设置生成方式。

- 按描述生成时，`custom` 保持默认的 `false`，用 `prompt` 描述音乐，最多 3,000 个 Unicode 字符。
- 使用自定义歌词时，设 `custom: true`，将歌词填入 `prompt`，最多 5,000 个 Unicode 字符。可同时提供 `title` 和 `style`，分别最多 80 和 1,000 个 Unicode 字符。
- 纯音乐设 `instrumental: true`。只有在 `custom` 和 `instrumental` 均为 `true` 时，才可以省略 `prompt`。
- `audio_format` 支持 `mp3`、`m4a` 和 `wav`，默认 `mp3`。JSON 请求体最多 64 KiB。

为每个新任务创建一次请求目录。下例生成爵士纯音乐，按用户需求修改 JSON。

```bash
mkdir -p out/audio || exit 1
request_dir=$(mktemp -d 'out/audio/suno-v6-wild.XXXXXXXXXXXXXXXX') || exit 1
cat > "$request_dir/request.json" <<'JSON' || exit 1
{
  "model": "suno",
  "version": "v6-wild",
  "prompt": "Warm jazz trio with brushed drums",
  "instrumental": true,
  "audio_format": "mp3"
}
JSON
printf '%s\n' "$request_dir"
```

## 提交任务

请求目录名用作本次幂等键。提交超时且未收到任务 ID 时，恢复原 `request_dir`，按原样重跑此段，保留相同的键和请求体。响应为 `409` 时核对键和请求体，避免再创建一项付费任务。成功提交后保存打印的任务 ID。

```bash
curl -q --fail-with-body -sS --max-time 60 'https://api.icodeeasy.ai/v1/music/generations' \
  -H "Authorization: Bearer ${ICODEEASY_API_KEY:?Set your iCodeEasy API key}" \
  -H 'Content-Type: application/json' \
  -H "Idempotency-Key: ${request_dir##*/}" \
  --data-binary "@$request_dir/request.json" \
  --output "$request_dir/submission.json" || exit "$?"
task_id=$(jq -er '.data[0].task_id' "$request_dir/submission.json") || exit 1
printf '%s\n' "$task_id"
```

## 等待和恢复

用同一账号的 iCodeEasy API Key 查询原任务。恢复时设置保存的 `task_id` 和 `request_dir`，直接从此处继续。只知道任务 ID 时，可在 `out/audio/` 下新建一个私有目录保存查询结果。

```bash
if [[ ! ${task_id:-} =~ ^mus_[a-zA-Z0-9_-]+$ ]]; then
  printf '%s\n' 'Invalid Suno task ID' >&2
  exit 1
fi
curl -q --fail-with-body -sS --max-time 30 \
  "https://api.icodeeasy.ai/v1/music/tasks/$task_id" \
  -H "Authorization: Bearer ${ICODEEASY_API_KEY:?Set your iCodeEasy API key}" \
  --output "$request_dir/status.json" || exit "$?"
jq -er '.data | [.version, .status, .progress] | @tsv' "$request_dir/status.json"
```

- 查询输出为实际版本、状态和进度。若响应中的 `data.version` 与 `v6-wild` 不同，用对应版本的 Skill 继续原任务。
- `pending`、`submitted` 或 `processing` 时，每隔约 10 秒查询一次。等待中断后报告任务 ID，稍后继续查询。
- `failed` 时报告失败。遇到 `unknown` 时保留任务 ID 与原幂等键，先跟进原任务。
- `completed` 时下载 `data.result.music` 的所有曲目。成功任务的实际费用取 `data.cost_rmb`，单位为人民币。

## 下载曲目

优先使用每首歌的 `download_url`，缺少时用 `audio_url`。这些签名地址用匿名 HTTPS 下载，避免把 API Key 发给下载地址或公开分享签名地址。签名过期时重新查询原任务。若没有保存请求 JSON，将下面的 `audio_format` 赋值替换为原任务的音频格式。

```bash
if [[ ! ${task_id:-} =~ ^mus_[a-zA-Z0-9_-]+$ ]]; then
  printf '%s\n' 'Invalid Suno task ID' >&2
  exit 1
fi
actual_version=$(jq -er --arg id "$task_id" '
  select(.data.id == $id) | .data.version | strings | select(length > 0)
' "$request_dir/status.json") || exit 1
if [[ $actual_version != "v6-wild" ]]; then
  printf 'Suno version is %s. Use the matching skill.\n' "$actual_version" >&2
  exit 1
fi
audio_format=$(jq -er '(.audio_format // "mp3") | select(. == "mp3" or . == "m4a" or . == "wav")' \
  "$request_dir/request.json") || exit 1
tracks=$(jq -er '
  select(.data.status == "completed") | .data.result.music[] |
  [(.audio_index | numbers), ((.download_url | select(type == "string" and length > 0)) // .audio_url)] |
  @tsv
' "$request_dir/status.json") || exit 1
while IFS=$'\t' read -r index url; do
  file="$request_dir/$task_id-$index.$audio_format"
  curl -q -fsSL --globoff --proto '=https' --proto-redir '=https' \
    --output "$file.part" --url "$url" || exit "$?"
  mv "$file.part" "$file" || exit "$?"
  printf '%s\n' "$file"
done <<< "$tracks"
```

交付本地音频路径及查询响应中的 `data.version`。详见 [模型 API 文档](https://icodeeasy.ai/docs/music-generation/?utm_source=icodeeasy_skills&utm_medium=owned)。

[查看价格](https://icodeeasy.ai/models/suno/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [在线试用](https://icodeeasy.ai/models/suno/?utm_source=icodeeasy_skills&utm_medium=owned#playground)
