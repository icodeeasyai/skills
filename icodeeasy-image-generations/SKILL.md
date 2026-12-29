---
name: icodeeasy-image-generations
description: Use when explicitly invoking $icodeeasy-image-generations, using the iCodeEasy Images API, or choosing among GPT Image, GPT Image 2.x Original, Gemini, Muse, HY Image, Qwen Image, Grok Imagine, MiniMax H3 Image, Midjourney, Seedream, and FLUX image models on iCodeEasy.
---

# iCodeEasy Image Generations

使用本 skill 的 `scripts/generate_image.py` 生成或编辑静态图片、查询任务及下载结果。生成 2.6 GIF 使用 `scripts/generate_image26_gif.py`。把脚本路径解析为绝对路径，从用户项目目录执行。

| 用户选择（静态图） | `--model` | 有参考图时的命令 |
| --- | --- | --- |
| Image 2，或未指定模型 | `gpt-image-2` | `edit` |
| Image 2.5 Flare / Sunburst | `gpt-image-2.5-flare` / `gpt-image-2.5-sunburst` | `edit` |
| Image 2.6 Flare / Sunburst | `gpt-image-2.6-flare` / `gpt-image-2.6-sunburst` | `edit` |
| Image 2 Original | `gpt-image-2-original` | `edit` |
| Image 2.5 Flare / Sunburst Original | `gpt-image-2.5-flare-original` / `gpt-image-2.5-sunburst-original` | `edit` |
| Image 2.6 Flare / Sunburst Original | `gpt-image-2.6-flare-original` / `gpt-image-2.6-sunburst-original` | `edit` |
| Gemini Nano Banana 3 Ext | `gemini-nano-banana-3-ext` | `generate`，仅 1K 单图 |
| Gemini Nano Banana 3 Original | `gemini-nano-banana-3` | `edit`，仅 1K 单图 |
| Gemini 3.1 Flash Image Preview、3 Pro Image Preview、2.5 Flash Image | [型号与示例](references/api.md#其他图片模型) | `edit`，最多 4 张 |
| Gemini Nano Banana 2.1、Muse、HY Image、Qwen、Grok Imagine 2.0、MiniMax H3 Image | [型号与示例](references/api.md#其他图片模型) | `generate` |
| Midjourney、Grok Imagine 1.0 和 2.0 Fast、Gemini 3.1 Flash Lite Image | [型号与示例](references/api.md#其他图片模型) | 此入口仅文生图 |
| Seedream | 默认 `seedream-5-5`；见 [Seedream 型号](references/api.md#seedream) | `generate` |
| FLUX | 默认 `flux-3-image`，FLUX 2 默认 `flux-2-pro`；见 [FLUX 型号](references/api.md#flux) | `generate` |

只说 Flare 或 Sunburst（也接受 `sunbrust` 的写法）时用 Image 2.6。指定 2.5 或 2.6 而未指定变体时用对应版本的 Flare。保留用户明确指定的版本、变体和输出格式。

用户明确指定 GPT Image Original 时选对应的独立 skill。使用本通用入口时显式传入对应的 `-original` ID。五款 Original 支持 1K、2K、4K PNG 和最多八张 PNG、JPEG 或 WebP 参考图，按实际用量结算。参数和示例见 [Original API 参考](references/api.md#gpt-image-2x-original)。

现有 2.6 中，Flare 的 2K、4K PNG 和 Sunburst 的 1K、2K、4K PNG 使用 Ext。现有两款 2.6 的纯文生 GIF 使用 Ext，带参考图的 GIF 使用 Original。

| 输出 | Flare | Sunburst |
| --- | --- | --- |
| Image 2.5 静态图 | [$image25-flare-icodeeasy](../image25-flare-icodeeasy/SKILL.md) | [$image25-sunburst-icodeeasy](../image25-sunburst-icodeeasy/SKILL.md) |
| Image 2.6 静态图 | [$image26-flare-icodeeasy](../image26-flare-icodeeasy/SKILL.md) | [$image26-sunburst-icodeeasy](../image26-sunburst-icodeeasy/SKILL.md) |
| Image 2.6 GIF | [$image26-gif-flare-icodeeasy](../image26-gif-flare-icodeeasy/SKILL.md) | [$image26-gif-sunburst-icodeeasy](../image26-gif-sunburst-icodeeasy/SKILL.md) |

Image 2 Original 静态图使用 [$image2-original-icodeeasy](../image2-original-icodeeasy/SKILL.md)。

| Original 输出 | Flare | Sunburst |
| --- | --- | --- |
| Image 2.5 静态图 | [$image25-flare-original-icodeeasy](../image25-flare-original-icodeeasy/SKILL.md) | [$image25-sunburst-original-icodeeasy](../image25-sunburst-original-icodeeasy/SKILL.md) |
| Image 2.6 静态图 | [$image26-flare-original-icodeeasy](../image26-flare-original-icodeeasy/SKILL.md) | [$image26-sunburst-original-icodeeasy](../image26-sunburst-original-icodeeasy/SKILL.md) |
| Image 2.6 GIF | [$image26-gif-flare-original-icodeeasy](../image26-gif-flare-original-icodeeasy/SKILL.md) | [$image26-gif-sunburst-original-icodeeasy](../image26-gif-sunburst-original-icodeeasy/SKILL.md) |

| 系列 | 各型号的独立入口 |
| --- | --- |
| Seedream 5 | [5.5](../seedream-5-5-icodeeasy/SKILL.md) · [5 Flash](../seedream-5-0-flash-icodeeasy/SKILL.md) · [5 Pro](../seedream-5-0-pro-icodeeasy/SKILL.md) · [5.0 Lite](../seedream-5-0-lite-icodeeasy/SKILL.md) |
| Seedream 4 | [4.5](../seedream-4-5-icodeeasy/SKILL.md) · [4.0](../seedream-4-0-icodeeasy/SKILL.md) |
| FLUX 2 | [Pro](../flux-2-pro-icodeeasy/SKILL.md) · [Max](../flux-2-max-icodeeasy/SKILL.md) · [Flex](../flux-2-flex-icodeeasy/SKILL.md) |
| FLUX 3 | [Image](../flux-3-image-icodeeasy/SKILL.md) · [Image Klein](../flux-3-image-klein-icodeeasy/SKILL.md) |

Gemini Nano Banana 3 Ext 使用 [$gemini-nano-banana-3-ext-icodeeasy](../gemini-nano-banana-3-ext-icodeeasy/SKILL.md)，生成 1K 到 8K 正方形 JPEG。原有 Gemini Nano Banana 3 和明确指定的 Original 使用 [$gemini-nano-banana-3-icodeeasy](../gemini-nano-banana-3-icodeeasy/SKILL.md)。默认生成 1K JPEG，[可选分辨率、编辑和透明 PNG](references/api.md#gemini-nano-banana-3)。

支持参考图的模型可用 `--image-file` 或 `--image-url` 添加参考图，可重复。尺寸、比例、参考图上限按[对应模型的 API 参考](references/api.md)选择。

单参考图的 FLUX 2 Pro、Max、Flex 默认做[本地参考图预处理](references/api.md#本地参考图预处理)。GPT Image Original 默认上传原图，用户明确要求缩小参考图时加 `--optimize-references`。用户说“不要压缩”或“原图直传”时直接加 `--keep-original`。遮罩参考图也用该选项。

```bash
python3 scripts/generate_image.py generate --model gpt-image-2.6-sunburst \
  --prompt "夕阳下的木质栈桥，水彩" --async --wait --download-dir ./out/images --json
```

用户明确要求通过本 skill 生成或编辑时，可调用付费 API。只询问模型、参数或价格时不发生成请求。认证依次读取 `OPENAI_API_KEY`、`ANTHROPIC_AUTH_TOKEN`，不要输出密钥。`--dry-run --json` 可在无密钥、无网络的情况下核对请求。

默认保存到项目的 `out/images/`，展示本地绝对路径，并说明实际使用的模型。结果链接按持有即可访问的敏感信息处理。提交成功后若轮询超时或下载失败，用 `poll TASK_ID --wait --download-dir ./out/images --json` 恢复原任务。

[图片生成与编辑 API](https://icodeeasy.ai/docs/image-generation/?utm_source=icodeeasy_skills&utm_medium=owned) · [图片计费规格](https://icodeeasy.ai/pricing/?utm_source=icodeeasy_skills&utm_medium=owned)
