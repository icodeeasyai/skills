# iCodeEasy Images API 参考

[iCodeEasy 图片生成 API](https://icodeeasy.ai/docs/image-generation/?utm_source=icodeeasy_skills&utm_medium=owned) 的主地址为 `https://api.icodeeasy.ai`，备用地址为 `https://jp.icodeeasy.ai`、`https://us.icodeeasy.ai`、`https://sg.icodeeasy.ai` 和 `https://hk.icodeeasy.ai`。脚本默认使用 `https://jp.icodeeasy.cc`，可通过 `--base-url` 选择以上任一地址。认证依次读取 `OPENAI_API_KEY`、`ANTHROPIC_AUTH_TOKEN`。

- `generate` → `POST /v1/images/generations`。
- `edit` → `POST /v1/images/edits`，用于 GPT Image、Gemini 3.1 Flash Image Preview、Gemini 3 Pro Image Preview、Gemini 2.5 Flash Image 和 Nano Banana 3 Original 的参考图编辑。
- `--async --wait` 提交异步任务并等待结果。仅传 `--async` 时保存 `task_id`；随后用 `poll TASK_ID --wait`，通过 `GET /v1/images/tasks/{task_id}` 查询。同步请求也会识别意外返回的异步任务。
- `--image-file` 转成 data URL；`--image-url` 接受公网 HTTPS URL 或图片 data URL。两个参数都可重复。`--dry-run --json` 检查请求，不提交，并省略内联图片内容。

## 本地参考图预处理

只带一张参考图的 FLUX 2 Pro、Max、Flex 默认预处理本地参考文件。五款 GPT Image Original 的静态图和两款 2.6 Original 的 GIF 默认上传原图，用户明确要求缩小参考图时加 `--optimize-references`。是否降低费用以任务账单为准。Ext 始终上传原图。

启用预处理后，普通静态 PNG、JPEG、WebP 大于 2,097,152 像素时等比缩至该上限。透明图、动图和单通道图原样上传。HTTPS URL 和 data URL 直接转交。

用户要求“不要压缩”或“原图直传”时直接加 `--keep-original`，遮罩参考图也用该选项。脚本读取并发送原文件字节，即使同时传了 `--optimize-references`。源文件保留原样。

预处理使用当前 Python 环境的 Pillow 或已安装的 ImageMagick。无法安全预处理时保留原图并在标准错误输出提示。`--dry-run --json` 同样会预检本地参考图，并将内联内容显示为 `<data-url>`。

## GPT Image

- 静态图模型 ID：`gpt-image-2`、`gpt-image-2.5-flare`、`gpt-image-2.5-sunburst`、`gpt-image-2.6-flare`、`gpt-image-2.6-sunburst`。
- Flare 适合快速迭代；Sunburst 适合细节与精确编辑。2.6 的 Sunburst 在中、高质量档的细节和多轮一致性更好，这是 [OpenAI 的模型定位](https://openai.com/index/introducing-images-2-6/)。明确指定变体时用完整模型 ID。
- `--resolution` 支持 `1k` / `2k` / `4k`，默认 `1k`。`--quality` 支持 `low` / `medium` / `high` / `auto`，默认 Image 2 为 `medium`，2.5/2.6 为 `auto`。比例用 `--aspect-ratio`。
- 参考图使用 `image_urls`。Image 2.6 最多八张，2K / 4K 的参考图使用 PNG、JPEG 或 WebP。Image 2 / 2.5 的公开目录保守上限为四张。
- 现有 2.6 模型的 Ext 适用范围见 [静态图](image26.md)和 [GIF](image26-gif.md)参考。

## GPT Image 2.x Original

| 模型 | `--model` | 静态图 skill |
| --- | --- | --- |
| Image 2 Original | `gpt-image-2-original` | [$image2-original-icodeeasy](../../image2-original-icodeeasy/SKILL.md) |
| Image 2.5 Flare Original | `gpt-image-2.5-flare-original` | [$image25-flare-original-icodeeasy](../../image25-flare-original-icodeeasy/SKILL.md) |
| Image 2.5 Sunburst Original | `gpt-image-2.5-sunburst-original` | [$image25-sunburst-original-icodeeasy](../../image25-sunburst-original-icodeeasy/SKILL.md) |
| Image 2.6 Flare Original | `gpt-image-2.6-flare-original` | [$image26-flare-original-icodeeasy](../../image26-flare-original-icodeeasy/SKILL.md) |
| Image 2.6 Sunburst Original | `gpt-image-2.6-sunburst-original` | [$image26-sunburst-original-icodeeasy](../../image26-sunburst-original-icodeeasy/SKILL.md) |

每次请求生成一个结果，按实际用量结算。静态图用 `generate_image.py`，文生图用 `generate`，参考图编辑用 `edit`。最多八张 PNG、JPEG 或 WebP 参考图，使用 `--image-file` 或 `--image-url` 添加。

- `--resolution` 选择 `1k`、`2k` 或 `4k`，默认 `1k`，输出 PNG。
- `--aspect-ratio` 支持 `auto`、`1:1`、`3:2`、`2:3`、`4:3`、`3:4`、`5:4`、`4:5`、`16:9`、`9:16`、`2:1`、`1:2`、`21:9`、`9:21`、`3:1` 和 `1:3`，默认 `auto`。
- `--quality` 支持 `auto`、`low`、`medium`、`high`，默认 `auto`。2.5 和 2.6 Original 也支持 `xhigh`、`max`。

```bash
python3 scripts/generate_image.py generate --model gpt-image-2.5-sunburst-original \
  --prompt "清晨港湾，水彩" --resolution 2k --aspect-ratio 16:9 --dry-run --json
```

两款 2.6 Original 可用 GIF 脚本生成动画，见 [GIF 参数和示例](image26-gif.md#image-26-original-gif)。接口契约见 [iCodeEasy 图片生成 API](https://icodeeasy.cc/docs/image-generation/#gpt-image-original)。

## Gemini Nano Banana 3

Ext 的模型 ID 为 `gemini-nano-banana-3-ext`。用 `generate` 生成单张正方形 JPEG，`--resolution` 支持 `1k`（默认）、`2k`、`4k` 或 `8k`，按分辨率逐张计费。仅 1K 可用 `--image-file` 或 `--image-url` 传入一张参考图，脚本将它放入 `image_urls`。[Ext 示例](../../gemini-nano-banana-3-ext-icodeeasy/SKILL.md)

Original 的模型 ID 保持 `gemini-nano-banana-3`。文生图用 `generate`，`--resolution` 可用 `1k`（默认，1:1）、`2k`（16:9）、`4k`（9:16）或 `8k`（1:1），脚本自动设置对应比例。默认输出 JPEG，1K 和 8K 可用 `--transparent` 生成透明 PNG。单图编辑用 `edit`，仅支持 1K。[型号与示例](../../gemini-nano-banana-3-icodeeasy/SKILL.md)

## 其他图片模型

用 `generate --model MODEL --prompt "描述"` 加上下表示例选项，附加 `--dry-run --json` 可离线预检。点击型号查看参考图数量、参数组合和完整示例。Midjourney 的独立图片模式会在同一任务中取回全部四张图片。

| 型号 | `--model` | 示例选项 |
| --- | --- | --- |
| [Muse Image](../../muse-image-icodeeasy/SKILL.md) | `muse-image` | `--aspect-ratio 3:2` |
| [HY Image 3.5 Preview](../../hy-image-v3-5-preview-icodeeasy/SKILL.md) | `hy-image-v3.5-preview` | `--resolution 2k --aspect-ratio 16:9 --seed 42` |
| [Qwen Image 3.0](../../qwen-image-3-0-icodeeasy/SKILL.md) | `qwen-image-3.0` | `--resolution 1k --aspect-ratio 3:4` |
| [Qwen Image 3.0 Pro](../../qwen-image-3-0-pro-icodeeasy/SKILL.md) | `qwen-image-3.0-pro` | `--resolution 2k --aspect-ratio 3:4` |
| [Grok Imagine 2.0 Fast](../../grok-imagine-2-0-fast-icodeeasy/SKILL.md) | `grok-imagine-2.0-fast` | `--aspect-ratio 16:9` |
| [Grok Imagine 2.0](../../grok-imagine-image-2-0-icodeeasy/SKILL.md) | `grok-imagine-image-2.0` | `--resolution 2k --quality medium --aspect-ratio 16:9` |
| [Gemini 3.1 Flash Image Preview](../../gemini-3-1-flash-image-preview-icodeeasy/SKILL.md) | `gemini-3.1-flash-image-preview` | `--resolution 2k --aspect-ratio 3:2` |
| [Gemini 3.1 Flash Lite](../../gemini-3-1-flash-lite-image-icodeeasy/SKILL.md) | `gemini-3.1-flash-lite-image` | `--resolution 1k --aspect-ratio 1:1` |
| [Gemini 2.5 Flash Image](../../gemini-2-5-flash-image-icodeeasy/SKILL.md) | `gemini-2.5-flash-image` | `--resolution 1k --aspect-ratio 16:9` |
| [Grok Imagine 1.0](../../grok-imagine-1-0-icodeeasy/SKILL.md) | `grok-imagine-1.0` | `--resolution 1k --aspect-ratio 3:2` |
| [Gemini 3 Pro Image Preview](../../gemini-3-pro-image-preview-icodeeasy/SKILL.md) | `gemini-3-pro-image-preview` | `--resolution 2k --aspect-ratio 4:5` |
| [Gemini Nano Banana 2.1](../../gemini-nano-banana-2-1-icodeeasy/SKILL.md) | `gemini-nano-banana-2.1` | `--resolution 1k --aspect-ratio 1:1` |
| [Midjourney](../../midjourney-icodeeasy/SKILL.md) | `midjourney` | `--midjourney-output separate` |
| [MiniMax H3 Image](../../minimax-h3-image-icodeeasy/SKILL.md) | `minimax-h3-image` | `--resolution 2k --aspect-ratio 16:9 --output-format png` |
| [MiniMax H3 Image Highspeed](../../minimax-h3-image-highspeed-icodeeasy/SKILL.md) | `minimax-h3-image-highspeed` | `--resolution 1k --aspect-ratio 1:1 --output-format webp` |

## Seedream

文生图和参考图生图都用 `generate`。脚本发送 `image_size`、`aspect_ratio`；参考图使用 `image_input`。

| `--model` | `--resolution`（粗体为默认） | 参考图上限 |
| --- | --- | --- |
| `seedream-5-5` | `1k`, `1.5k`, **`2k`** | 10 |
| `seedream-5-0-flash` / `seedream-5-0-pro` | **`1k`**, `1.5k`, `2k` | 8 |
| `seedream-4-5` | **`2k`**, `4k` | 8 |
| `seedream-4-0` | `1k`, **`2k`**, `4k` | 8；提示词最多 1000 字符 |
| `doubao-seedream-5-0-lite` | **`2k`**, `3k` | 脚本最多接受 8 张，以实际任务为准 |

默认比例 `1:1`。5.5、5 Flash / Pro 支持 `1:1`, `4:3`, `3:4`, `16:9`, `9:16`, `3:2`, `2:3`, `2:1`, `1:2`, `21:9`；4.5 / 4.0 另支持 `9:21`。Lite 支持其中的 `1:1`, `4:3`, `3:4`, `16:9`, `9:16`, `3:2`, `2:3`, `21:9`。

## FLUX

文生图和参考图生图都用 `generate`。参考图使用 `image_input`，最多八张。

| 系列 | `--model` | 尺寸参数 |
| --- | --- | --- |
| FLUX 2 | `flux-2-pro`, `flux-2-max`, `flux-2-flex` | `--size WIDTHxHEIGHT`，默认 `1024x1024`。每边至少 64，输出最多 4 MP；输出与参考图合计最多 9 MP。 |
| FLUX 3 | `flux-3-image`, `flux-3-image-klein` | `--resolution 768sq/1k/1.5k/2k/4k`，默认 `1k`；`--aspect-ratio` 默认 `1:1`。 |

FLUX 3 支持 `1:1`, `9:16`, `16:9`, `2:3`, `3:2`, `4:5`, `5:4`，使用档位和比例而非像素尺寸。`--seed` 支持 FLUX 2 和 FLUX 3 Image Klein，范围 `0` 至 `4294967295`。

## 恢复和结果

图片链接来自同步响应的 `data[].url`，或异步任务的 `result_urls` 和首张图的 `result_url`。`--download-dir` 保存文件；结果链接无需密钥即可访问，不应公开分享。实际价格以成功任务的账单为准。
