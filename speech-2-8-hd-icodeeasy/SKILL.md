---
name: speech-2-8-hd-icodeeasy
description: Use when the user requests text-to-speech on iCodeEasy with the exact model MiniMax Speech 2.8 HD (speech-2.8-hd), or invokes $speech-2-8-hd-icodeeasy.
---

# MiniMax Speech 2.8 HD via iCodeEasy

向 `POST /v1/audio/speech` 发送 JSON，固定使用 `model` 为 `speech-2.8-hd`。把用户想朗读的原文填入 `input`。用户已要求生成语音时才提交付费请求，只咨询用法时提供说明。费用按实际计费字符数结算。 [查看价格](https://icodeeasy.ai/models/speech-2-8-hd/?utm_source=icodeeasy_skills&utm_medium=owned#pricing)

- `input` 不能为空。必须少于 10,000 个 Unicode 字符。完整 JSON 请求体最多 16 KiB。文本超过限额时，按句分段，逐段检查序列化后的 UTF-8 请求大小。
- `voice` 默认是 `male-qn-qingse`。仅在用户指定了此模型兼容的音色时替换默认值。
- `response_format` 默认 `mp3`（`audio/mpeg`），也支持 `wav`（`audio/wav`）。

## 合成并保存

从环境读取 `ICODEEASY_API_KEY`。认证只发往 `api.icodeeasy.ai` 或官方备用域名 `jp.icodeeasy.ai`、`us.icodeeasy.ai`、`sg.icodeeasy.ai`、`hk.icodeeasy.ai`。替换样例原文时，用 JSON 编码器处理引号和换行。

```bash
(
  : "${ICODEEASY_API_KEY:?Set your iCodeEasy API key}"
  mkdir -p out/audio || exit 1
  run_dir=$(mktemp -d out/audio/speech.XXXXXX) || exit 1
  output="$run_dir/speech-2.8-hd.mp3"
  trap 'rm -rf "$run_dir"' EXIT
  response=$(curl -q -fsS 'https://api.icodeeasy.ai/v1/audio/speech' \
    -H "Authorization: Bearer $ICODEEASY_API_KEY" \
    -H 'Content-Type: application/json' \
    --dump-header "$run_dir/headers" --output "$run_dir/audio.part" \
    --write-out '%{http_code} %{content_type}' --data-binary @- <<'JSON'
{"model":"speech-2.8-hd","input":"你好，欢迎使用语音合成。","voice":"male-qn-qingse","response_format":"mp3"}
JSON
  ) || { grep -i '^x-request-id:' "$run_dir/headers" >&2; exit 1; }
  if [ "${response%%;*}" != '200 audio/mpeg' ] || [ ! -s "$run_dir/audio.part" ]; then
    printf 'Unexpected speech response: %s\n' "$response" >&2
    exit 1
  fi
  mv "$run_dir/audio.part" "$output" || exit 1
  rm "$run_dir/headers" || exit 1
  trap - EXIT
  printf '%s\n' "$output"
)
```

每次调用会在 `out/audio/` 下生成独立目录。分段合成时保持音色和格式一致，按原文顺序交付各段音频。更改格式时同步修改请求、检查的响应类型和文件扩展名。失败时用 HTTP 状态和 `X-Request-Id` 排查。提交超时或断线时，先从用量记录确认是否已结算，再决定是否重新提交。 [API 参数](https://icodeeasy.ai/docs/speech-2-8-hd/?utm_source=icodeeasy_skills&utm_medium=owned)
