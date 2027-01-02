# Ice Skills

I Code Easy 的 Agent Skills，支持 Codex 和 Claude Code，使用同一套模型说明与调用脚本。

English version: [README.en.md](README.en.md)

## 太长不看版

直接把这句话发给 Codex 或 Claude Code。

```text
请按 README 把 https://github.com/icodeeasyai/skills 里的技能安装到我正在用的客户端。
```

## 安装目录与调用

先在当前终端选择安装目录，再运行下方对应的安装命令。命令使用 `curl` 和 `tar`，会把模型入口和共享脚本放在同一目录下。

| 客户端 | 安装目录 | 聊天中的调用 |
| --- | --- | --- |
| Codex，已有本仓库安装 | `~/.codex/skills/` | `$seedance-2-5-flash-icodeeasy` |
| Codex，新安装 | `~/.agents/skills/` | `$seedance-2-5-flash-icodeeasy` |
| Claude Code | `~/.claude/skills/` | `/seedance-2-5-flash-icodeeasy` |

已有 Codex 安装可直接运行下方命令，默认更新 `~/.codex/skills/`。如果已安装在 `~/.agents/skills/`，继续选择该目录。为同一客户端保留一份安装，避免重复发现同名 skill。

新安装 Codex 时，在当前终端运行：

```bash
export ICODEEASY_SKILLS_DIR="$HOME/.agents/skills"
```

安装到 Claude Code 时，在当前终端运行：

```bash
export ICODEEASY_SKILLS_DIR="$HOME/.claude/skills"
```

切回旧版 Codex 安装目录时，设置 `ICODEEASY_SKILLS_DIR="$HOME/.codex/skills"`。安装或更新后，重新启动所用客户端并开始新聊天。下面的 `$skill-name` 示例用于 Codex，在 Claude Code 中使用 `/skill-name`，后面的生成要求相同。

## 离线预览请求

在仓库根目录用 Python 3 运行以下命令。预检只打印请求，不联网，无需 API Key。实际生成会收费，请先核对型号和计费条件。

| 示例 | 模型资料 |
| --- | --- |
| Image 2.6 Sunburst · 1K PNG | [查看价格](https://icodeeasy.ai/models/gpt-image-2-6-sunburst/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [API 参数](https://icodeeasy.ai/docs/model-gpt-image-2-6-sunburst/?utm_source=icodeeasy_skills&utm_medium=owned) · [在线试用](https://icodeeasy.ai/models/gpt-image-2-6-sunburst/?utm_source=icodeeasy_skills&utm_medium=owned#playground) |
| Seedance 2.5 Flash · 6 s | [查看价格](https://icodeeasy.ai/models/doubao-seedance-2-5-flash/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [API 参数](https://icodeeasy.ai/docs/model-doubao-seedance-2-5-flash/?utm_source=icodeeasy_skills&utm_medium=owned) · [在线试用](https://icodeeasy.ai/models/doubao-seedance-2-5-flash/?utm_source=icodeeasy_skills&utm_medium=owned#playground) |
| ElevenLabs Sound Effects v3 · 5 s | [查看价格](https://icodeeasy.ai/models/elevenlabs-sfx-v3/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [API 参数](https://icodeeasy.ai/docs/elevenlabs-sfx-v3/?utm_source=icodeeasy_skills&utm_medium=owned) |

```bash
python3 icodeeasy-image-generations/scripts/generate_image26.py generate --base-url https://api.icodeeasy.ai --model gpt-image-2.6-sunburst --prompt "Blue ceramic cup by a rainy window" --json --dry-run
python3 icodeeasy-video-generations/scripts/doubao_seedance_2_5_flash.py --json run --prompt "Slow push toward a steaming blue cup by a rainy window" --ratio 16:9 --duration 6 --output ./out/cup.mp4 --dry-run
python3 elevenlabs-audio-icodeeasy/scripts/generate_audio.py --model elevenlabs-sfx-v3 --text "Soft rain tapping against a window" --duration-seconds 5 --loop --dry-run
```

[雨窗咖啡馆示例项目](examples/README.md)把同一只蓝陶杯用于图片、短片、雨声音效和 3D 道具。下载完整仓库后运行 `python3 examples/preview.py`，离线核对画幅和时长。另有三款语音模型的[试听、费用与耗时对比](https://icodeeasy.ai/docs/model-comparison/?utm_source=icodeeasy_skills&utm_medium=owned)，可离线复核同一段旁白的请求参数。

用 `python3 examples/preview.py geometry` 离线预览[混元 3D 3.6 单图生成白模](examples/README.md#geometry)的请求。提交自己的图片前，可先查看[价格](https://icodeeasy.ai/models/hy-3d-3-6/?utm_source=icodeeasy_skills&utm_medium=owned#pricing)和 [API 参数](https://icodeeasy.ai/docs/hy-3d-3-6/?utm_source=icodeeasy_skills&utm_medium=owned)。

用 `python3 examples/preview.py geometry --flash` 预览同一张图在混元 3D 3.6 Flash 上的请求。请单独核对 [Flash 价格](https://icodeeasy.ai/models/hy-3d-3-6-flash/?utm_source=icodeeasy_skills&utm_medium=owned#pricing)和 [Flash API 参数](https://icodeeasy.ai/docs/hy-3d-3-6-flash/?utm_source=icodeeasy_skills&utm_medium=owned)。

## Skills

### 图片生成

按模型和输出格式选择 skill，直接描述想要的画面。

| 模型与输出 | Skill |
| --- | --- |
| Image 2 | [image2-icodeeasy](image2-icodeeasy/SKILL.md) |
| Image 2.5 静态图片 | [Flare](image25-flare-icodeeasy/SKILL.md) · [Sunburst](image25-sunburst-icodeeasy/SKILL.md) |
| Image 2.6 静态图片 | [Flare](image26-flare-icodeeasy/SKILL.md) · [Sunburst](image26-sunburst-icodeeasy/SKILL.md) |
| Image 2.6 GIF | [Flare](image26-gif-flare-icodeeasy/SKILL.md) · [Sunburst](image26-gif-sunburst-icodeeasy/SKILL.md) |
| Image 2 Original | [image2-original-icodeeasy](image2-original-icodeeasy/SKILL.md) |
| Image 2.5 Original 静态图片 | [Flare](image25-flare-original-icodeeasy/SKILL.md) · [Sunburst](image25-sunburst-original-icodeeasy/SKILL.md) |
| Image 2.6 Original 静态图片 | [Flare](image26-flare-original-icodeeasy/SKILL.md) · [Sunburst](image26-sunburst-original-icodeeasy/SKILL.md) |
| Image 2.6 Original GIF | [Flare](image26-gif-flare-original-icodeeasy/SKILL.md) · [Sunburst](image26-gif-sunburst-original-icodeeasy/SKILL.md) |
| Muse Image | [muse-image-icodeeasy](muse-image-icodeeasy/SKILL.md) |
| HY Image 3.5 Preview | [hy-image-v3-5-preview-icodeeasy](hy-image-v3-5-preview-icodeeasy/SKILL.md) |
| Qwen Image 3.0 | [qwen-image-3-0-icodeeasy](qwen-image-3-0-icodeeasy/SKILL.md) |
| Qwen Image 3.0 Pro | [qwen-image-3-0-pro-icodeeasy](qwen-image-3-0-pro-icodeeasy/SKILL.md) |
| Grok Imagine 2.0 Fast | [grok-imagine-2-0-fast-icodeeasy](grok-imagine-2-0-fast-icodeeasy/SKILL.md) |
| Grok Imagine 2.0 | [grok-imagine-image-2-0-icodeeasy](grok-imagine-image-2-0-icodeeasy/SKILL.md) |
| Gemini 3.1 Flash Image Preview | [gemini-3-1-flash-image-preview-icodeeasy](gemini-3-1-flash-image-preview-icodeeasy/SKILL.md) |
| Gemini 3.1 Flash Lite | [gemini-3-1-flash-lite-image-icodeeasy](gemini-3-1-flash-lite-image-icodeeasy/SKILL.md) |
| Gemini 2.5 Flash Image | [gemini-2-5-flash-image-icodeeasy](gemini-2-5-flash-image-icodeeasy/SKILL.md) |
| Grok Imagine 1.0 | [grok-imagine-1-0-icodeeasy](grok-imagine-1-0-icodeeasy/SKILL.md) |
| Gemini 3 Pro Image Preview | [gemini-3-pro-image-preview-icodeeasy](gemini-3-pro-image-preview-icodeeasy/SKILL.md) |
| Gemini Nano Banana 2.1 | [gemini-nano-banana-2-1-icodeeasy](gemini-nano-banana-2-1-icodeeasy/SKILL.md) |
| Midjourney | [midjourney-icodeeasy](midjourney-icodeeasy/SKILL.md) |
| MiniMax H3 Image | [minimax-h3-image-icodeeasy](minimax-h3-image-icodeeasy/SKILL.md) |
| MiniMax H3 Image Highspeed | [minimax-h3-image-highspeed-icodeeasy](minimax-h3-image-highspeed-icodeeasy/SKILL.md) |
| Gemini Nano Banana 3 Ext | [gemini-nano-banana-3-ext-icodeeasy](gemini-nano-banana-3-ext-icodeeasy/SKILL.md) |
| Gemini Nano Banana 3 Original | [gemini-nano-banana-3-icodeeasy](gemini-nano-banana-3-icodeeasy/SKILL.md) |
| Seedream 5 | [5.5](seedream-5-5-icodeeasy/SKILL.md) · [5 Flash](seedream-5-0-flash-icodeeasy/SKILL.md) · [5 Pro](seedream-5-0-pro-icodeeasy/SKILL.md) · [5.0 Lite](seedream-5-0-lite-icodeeasy/SKILL.md) |
| Seedream 4 | [4.5](seedream-4-5-icodeeasy/SKILL.md) · [4.0](seedream-4-0-icodeeasy/SKILL.md) |
| FLUX 2 | [Pro](flux-2-pro-icodeeasy/SKILL.md) · [Max](flux-2-max-icodeeasy/SKILL.md) · [Flex](flux-2-flex-icodeeasy/SKILL.md) |
| FLUX 3 | [Image](flux-3-image-icodeeasy/SKILL.md) · [Image Klein](flux-3-image-klein-icodeeasy/SKILL.md) |
| NovelAI V5 Full | [novelai-v5-full-icodeeasy](novelai-v5-full-icodeeasy/SKILL.md) |
| NovelAI V5 Curated | [novelai-v5-curated-icodeeasy](novelai-v5-curated-icodeeasy/SKILL.md) |
| NovelAI V4.5 Full | [novelai-v4-5-full-icodeeasy](novelai-v4-5-full-icodeeasy/SKILL.md) |
| NovelAI V4.5 Curated | [novelai-v4-5-curated-icodeeasy](novelai-v4-5-curated-icodeeasy/SKILL.md) |

例如，使用 `$image26-sunburst-icodeeasy 生成一张咖啡杯产品图` 或 `$image26-gif-flare-icodeeasy 生成一盏轻轻摇晃的灯笼 GIF`。生成后会等待完成、下载并展示图片。静态图片编辑时附上参考图即可。

现有 Image 2.6 静态图片按成功结果收费。Flare 和 Sunburst 的 1K PNG 每张 ¥0.0833，2K 每张 ¥0.294，4K 每张 ¥0.392。Flare 的 2K、4K PNG 和 Sunburst 的 1K、2K、4K PNG 使用 Ext。2K 和 4K 的参考图使用 PNG、JPEG 或 WebP。

现有 2.6 纯文生 GIF 使用 Ext，标准价为每个成功结果 ¥0.0833。带参考图时使用 Original，按实际用量结算。帧数、帧间隔和尺寸由模型自动设置。

用 `$image26-sunburst-original-icodeeasy 画一张港湾水彩` 生成 Original PNG，或用 `$image26-gif-flare-original-icodeeasy 生成一盏轻轻摇晃的灯笼 GIF` 生成 Original GIF。五款 Original 均按实际用量结算。

Gemini Nano Banana 3 的两个版本都支持 1K、2K、4K、8K 文生图和 1K 单图编辑。Ext 按分辨率逐张计费，生成正方形 JPEG。试试 `$gemini-nano-banana-3-ext-icodeeasy 画一张海边灯塔`。Original 保留原有分辨率对应的画幅，并支持 1K 和 8K 透明 PNG。

以下命令会安装或更新所有图片与 GIF skill 及其共用脚本。下载和解包成功后才覆盖已有文件。

```bash
(
  skills_dir="${ICODEEASY_SKILLS_DIR:-$HOME/.codex/skills}"
  update_dir=$(mktemp -d) || exit 1
  trap 'rm -rf "$update_dir"' EXIT
  set -- icodeeasy-image-generations image26-flare-icodeeasy image26-gif-flare-icodeeasy \
         muse-image-icodeeasy hy-image-v3-5-preview-icodeeasy qwen-image-3-0-icodeeasy \
         qwen-image-3-0-pro-icodeeasy grok-imagine-2-0-fast-icodeeasy grok-imagine-image-2-0-icodeeasy \
         image2-icodeeasy image2-original-icodeeasy gemini-3-1-flash-image-preview-icodeeasy \
         gemini-3-1-flash-lite-image-icodeeasy gemini-2-5-flash-image-icodeeasy grok-imagine-1-0-icodeeasy \
         image25-flare-icodeeasy image25-flare-original-icodeeasy gemini-3-pro-image-preview-icodeeasy \
         seedream-5-0-lite-icodeeasy image25-sunburst-icodeeasy image25-sunburst-original-icodeeasy \
         image26-flare-original-icodeeasy image26-gif-flare-original-icodeeasy image26-sunburst-icodeeasy \
         image26-gif-sunburst-icodeeasy image26-sunburst-original-icodeeasy image26-gif-sunburst-original-icodeeasy \
         gemini-nano-banana-3-ext-icodeeasy gemini-nano-banana-3-icodeeasy \
         gemini-nano-banana-2-1-icodeeasy flux-2-pro-icodeeasy \
         midjourney-icodeeasy novelai-v5-full-icodeeasy novelai-v5-curated-icodeeasy \
         novelai-v4-5-full-icodeeasy novelai-v4-5-curated-icodeeasy seedream-5-5-icodeeasy \
         seedream-5-0-flash-icodeeasy seedream-5-0-pro-icodeeasy seedream-4-5-icodeeasy \
         seedream-4-0-icodeeasy minimax-h3-image-icodeeasy minimax-h3-image-highspeed-icodeeasy \
         flux-2-max-icodeeasy flux-2-flex-icodeeasy flux-3-image-icodeeasy \
         flux-3-image-klein-icodeeasy
  curl -fL https://github.com/icodeeasyai/skills/archive/refs/heads/main.tar.gz -o "$update_dir/skills.tar.gz" &&
  tar -xzf "$update_dir/skills.tar.gz" -C "$update_dir" || exit 1
  for skill_name do
    test -f "$update_dir/skills-main/$skill_name/SKILL.md" || exit 1
  done
  for skill_name do
    mkdir -p "$skills_dir/$skill_name" &&
    cp -R "$update_dir/skills-main/$skill_name/." "$skills_dir/$skill_name/" || exit 1
  done
)
```

旧版安装更新后，可从所选安装目录删除 `image25-icodeeasy`、`image26-icodeeasy`、`image26-gif-icodeeasy`、`seedream-icodeeasy`、`flux-icodeeasy` 和 `novelai-icodeeasy` 各目录中的 `SKILL.md`。目录里的其他文件可保留。重启客户端后，旧入口会从技能列表消失。

配置 API Key 后，在新聊天中直接调用对应 skill。

```bash
export OPENAI_API_KEY="<your-api-key>"
```

认证也兼容 `ANTHROPIC_AUTH_TOKEN`。图片与下载输出放在项目的 `out/images/`。图片结果链接长期有效，按敏感信息处理。

NovelAI 各 Skill 使用同一个 iCodeEasy API Key，变量为 `ICODEEASY_API_KEY`。

[icodeeasy-image-generations](icodeeasy-image-generations/SKILL.md) 是通用生图入口，未指定模型时使用 Image 2。指定 Image 2.5 或 2.6 而未指定变体时，默认使用对应版本的 Flare。

#### 本地像素网格校正（Pixel Snap）

所有静态图模型都支持这一步。可以直接说“用 Pixel Snap 对齐这张像素画的网格，保留原图”。已有图片时直接在本地处理，无需生成新图。普通生图默认不校正。

上面的图片安装命令已包含[脚本和用法](icodeeasy-image-generations/SKILL.md#pixel-snap)。手动安装时请完整复制 `icodeeasy-image-generations` 目录。使用 Node.js 20 或更新版本，无需安装 npm 包、联网或提供密钥。将示例路径换成项目中的本地文件。

```bash
node "${ICODEEASY_SKILLS_DIR:-$HOME/.codex/skills}/icodeeasy-image-generations/scripts/pixel_snap.mjs" \
  ./out/images/source.png ./out/images/source-snap.png
```

支持静态 PNG、JPEG 和 WebP，文件上限为 100 MiB，每边 3–10000 像素，总像素不超过 18,000,000。8K 等超限图片先在本地缩小副本。静态 WebP 和带 EXIF 的 JPEG 会用本机已有的 ImageMagick (`magick`) 按显示方向转换。缺少该工具时，请先按正确方向另存为 PNG。

结果写入新的 PNG，尺寸可能缩小。默认自动检测网格并使用 16 色。可追加 `--colors 32` 调整色数，或用 `--pixel-size 8` 指定每格占原图的 8 像素。

### 3D 生成与视频生成

Seedance 2.x 新任务始终生成有声视频，按有声价计费。旧命令仍可传 `--no-generate-audio`，但不会关闭音轨。Seedance 1.5 Pro 仍可生成无声视频。

| 模型 | Skill |
| --- | --- |
| 混元 3D 3.6 | [hunyuan-3d-3-6-icodeeasy](hunyuan-3d-3-6-icodeeasy/SKILL.md) |
| 混元 3D 3.6 Flash | [hunyuan-3d-3-6-flash-icodeeasy](hunyuan-3d-3-6-flash-icodeeasy/SKILL.md) |
| Tripo H3.1 | [tripo-h3-1-icodeeasy](tripo-h3-1-icodeeasy/SKILL.md) |
| Tripo H3.5 | [tripo-h3-5-icodeeasy](tripo-h3-5-icodeeasy/SKILL.md) |
| Tripo P1 | [tripo-p1-icodeeasy](tripo-p1-icodeeasy/SKILL.md) |
| Tripo P2 | [tripo-p2-icodeeasy](tripo-p2-icodeeasy/SKILL.md) |
| Kling 4.0 Flash | [kling-v4-flash-icodeeasy](kling-v4-flash-icodeeasy/SKILL.md) |
| Seedance 2.6 | [seedance-2-6-icodeeasy](seedance-2-6-icodeeasy/SKILL.md) |
| Seedance 2.6 Flash | [seedance-2-6-flash-icodeeasy](seedance-2-6-flash-icodeeasy/SKILL.md) |
| Kling 3.0 Turbo | [kling-3-0-turbo-icodeeasy](kling-3-0-turbo-icodeeasy/SKILL.md) |
| Kling V3 | [kling-v3-icodeeasy](kling-v3-icodeeasy/SKILL.md) |
| Kling V3 Omni | [kling-v3-omni-icodeeasy](kling-v3-omni-icodeeasy/SKILL.md) |
| Kling V3 Motion Control | [kling-v3-motion-control-icodeeasy](kling-v3-motion-control-icodeeasy/SKILL.md) |
| Grok Imagine 1.5 Video | [grok-imagine-1-5-video-icodeeasy](grok-imagine-1-5-video-icodeeasy/SKILL.md) |
| Kling 4 | [kling-v4-icodeeasy](kling-v4-icodeeasy/SKILL.md) |
| FLUX 3 Video | [flux-3-video-icodeeasy](flux-3-video-icodeeasy/SKILL.md) |
| Vidu Q4 Preview | [viduq4-preview-icodeeasy](viduq4-preview-icodeeasy/SKILL.md) |
| Vidu Q3 | [viduq3-icodeeasy](viduq3-icodeeasy/SKILL.md) |
| Vidu Q3 Pro | [viduq3-pro-icodeeasy](viduq3-pro-icodeeasy/SKILL.md) |
| Vidu Q3 Turbo | [viduq3-turbo-icodeeasy](viduq3-turbo-icodeeasy/SKILL.md) |
| Vidu Q3 Mix | [viduq3-mix-icodeeasy](viduq3-mix-icodeeasy/SKILL.md) |
| Gemini Omni 1.1 Flash | [gemini-omni-1-1-flash-icodeeasy](gemini-omni-1-1-flash-icodeeasy/SKILL.md) |
| Gemini Omni Flash Preview | [gemini-omni-flash-preview-icodeeasy](gemini-omni-flash-preview-icodeeasy/SKILL.md) |
| Gemini Omni 1.2 Flash | [gemini-omni-1-2-flash-icodeeasy](gemini-omni-1-2-flash-icodeeasy/SKILL.md) |
| Veo 3.1 Fast | [veo3-1-fast-icodeeasy](veo3-1-fast-icodeeasy/SKILL.md) |
| Wan 3.0 Video | [wan3-0-video-icodeeasy](wan3-0-video-icodeeasy/SKILL.md) |
| Kling 4.5 Preview | [kling-v4-5-preview-icodeeasy](kling-v4-5-preview-icodeeasy/SKILL.md) |
| HappyWan | [happywan-icodeeasy](happywan-icodeeasy/SKILL.md) |
| HappyWan Prime | [happywan-prime-icodeeasy](happywan-prime-icodeeasy/SKILL.md) |
| PixVerse V7 | [pixverse-v7-icodeeasy](pixverse-v7-icodeeasy/SKILL.md) |
| Seedance 2.5 | [seedance-2-5-icodeeasy](seedance-2-5-icodeeasy/SKILL.md) |
| Seedance 2.5 Flash | [seedance-2-5-flash-icodeeasy](seedance-2-5-flash-icodeeasy/SKILL.md) |
| Seedance 2.0 | [seedance-2-0-icodeeasy](seedance-2-0-icodeeasy/SKILL.md) |
| Seedance 2.0 Fast | [seedance-2-0-fast-icodeeasy](seedance-2-0-fast-icodeeasy/SKILL.md) |
| Seedance 2.0 Mini | [seedance-2-0-mini-icodeeasy](seedance-2-0-mini-icodeeasy/SKILL.md) |
| Seedance 1.5 Pro | [seedance-1-5-pro-icodeeasy](seedance-1-5-pro-icodeeasy/SKILL.md) |
| MiniMax H3 视频 | [minimax-h3-icodeeasy](minimax-h3-icodeeasy/SKILL.md) |

[通用 3D skill](icodeeasy-3d-generations/SKILL.md) 支持生成、报价、任务恢复，以及绑定骨骼、格式转换等 10 项后处理操作。[通用视频 skill](icodeeasy-video-generations/SKILL.md) 提供提交、轮询和下载脚本。使用参考素材时，请先核对模型接受[公网地址还是已上传的素材 ID](icodeeasy-video-generations/references/api.md#reference-media)。

下面的命令安装或更新各模型入口及其共用脚本。

```bash
(
  skills_dir="${ICODEEASY_SKILLS_DIR:-$HOME/.codex/skills}"
  update_dir=$(mktemp -d) || exit 1
  trap 'rm -rf "$update_dir"' EXIT
  set -- icodeeasy-3d-generations icodeeasy-video-generations seedance-2-5-icodeeasy \
         kling-v4-flash-icodeeasy seedance-2-6-icodeeasy seedance-2-6-flash-icodeeasy seedance-2-5-flash-icodeeasy \
         seedance-2-0-icodeeasy seedance-2-0-fast-icodeeasy seedance-2-0-mini-icodeeasy \
         seedance-1-5-pro-icodeeasy minimax-h3-icodeeasy \
         kling-3-0-turbo-icodeeasy kling-v3-icodeeasy kling-v3-omni-icodeeasy \
         kling-v3-motion-control-icodeeasy \
         grok-imagine-1-5-video-icodeeasy kling-v4-icodeeasy flux-3-video-icodeeasy \
         viduq4-preview-icodeeasy viduq3-icodeeasy viduq3-pro-icodeeasy \
         viduq3-turbo-icodeeasy viduq3-mix-icodeeasy gemini-omni-1-1-flash-icodeeasy \
         gemini-omni-flash-preview-icodeeasy gemini-omni-1-2-flash-icodeeasy veo3-1-fast-icodeeasy \
         wan3-0-video-icodeeasy kling-v4-5-preview-icodeeasy happywan-icodeeasy \
         happywan-prime-icodeeasy pixverse-v7-icodeeasy tripo-h3-1-icodeeasy \
         tripo-h3-5-icodeeasy tripo-p1-icodeeasy tripo-p2-icodeeasy \
         hunyuan-3d-3-6-icodeeasy hunyuan-3d-3-6-flash-icodeeasy
  curl -fL https://github.com/icodeeasyai/skills/archive/refs/heads/main.tar.gz -o "$update_dir/skills.tar.gz" &&
  tar -xzf "$update_dir/skills.tar.gz" -C "$update_dir" || exit 1
  for skill_name do
    test -f "$update_dir/skills-main/$skill_name/SKILL.md" || exit 1
  done
  for skill_name do
    mkdir -p "$skills_dir/$skill_name" &&
    cp -R "$update_dir/skills-main/$skill_name/." "$skills_dir/$skill_name/" || exit 1
  done
)
```

混元 3D 3.0、3.1、Express 以及混元单独的贴图、重拓扑、UV 展开操作已下架。新建生成任务可用 3.6 或 3.6 Flash，已有任务可用原任务 ID 或幂等键[查询和下载](icodeeasy-3d-generations/SKILL.md#恢复原任务)。更新后，可将旧的 `hunyuan-3d-3-0-icodeeasy`、`hunyuan-3d-3-1-icodeeasy` 和 `hunyuan-3d-express-icodeeasy` 目录移出安装目录，重启客户端即可隐藏旧入口。

Kling Video O1、Kling 2.6 和 Kling 2.6 Motion Control 已下架。已有任务可用原任务 ID [查询和下载](icodeeasy-video-generations/references/api.md#recover-a-task)。更新后，可从安装目录下的 `kling-video-o1-icodeeasy`、`kling-v2-6-icodeeasy` 和 `kling-v2-6-motion-control-icodeeasy` 目录移除各自的 `SKILL.md`，重启客户端即可隐藏旧入口。

升级后，若已安装旧的品牌入口，可从所选安装目录下的 `hunyuan-3d-icodeeasy`、`tripo-3d-icodeeasy`、`seedance-icodeeasy` 目录移除各自的 `SKILL.md`。重启客户端后，使用上表中的模型入口。

在环境中配置 iCodeEasy 的账号 API Key，避免和其他服务的 Key 混用。

```bash
export ICODEEASY_API_KEY="<your-api-key>"
```

例如 `$hunyuan-3d-3-6-icodeeasy 生成一个带纹理的蓝色陶杯并保存为 GLB`，或 `$seedance-2-5-flash-icodeeasy 生成一段 6 秒的湖面晨雾视频`。实际创建任务会产生付费调用，获得授权后使用 `--confirm-paid`。可以先用 `--dry-run` 检查请求，3D 任务还可以用 `quote` 查询当前报价。

3D 付费任务请先为每笔购买保存唯一的幂等键，并将 `max_price_rmb` 设为获批的正数报价上限。执行 `create` 或 `run` 时同时传 `--confirm-paid --max-price-rmb "$max_price_rmb" --idempotency-key "$task_key"`。遇到 `409 price_changed`，确认本次购买未受理后再重新查价并取得授权。

提交结果不确定且未收到任务 ID 时，用 `lookup --idempotency-key "$task_key"` 只读查询原键。查单 `404` 或重试 `409` 都不能排除原单随后成交。稍后继续查原键，勿换键重发。若 `503` 回包中的 `task.status` 为 `completed`，任务已经结算，至少等 5 秒再查该任务获取新链接。

3D 命令须完整拼写参数。`run --output PATH` 和 `download TASK_ID --output PATH` 会同时保存 glTF 或 OBJ 引用的数据、材质和贴图。每个任务请使用独立目录，交付时一并保留 `output` 和 `sidecars` 中的文件。缺件或重名冲突时，按[下载说明](icodeeasy-3d-generations/references/operations.md)恢复原任务。

等待或下载中断时，保存任务 ID 并查询、下载同一任务。成功的视频也可以从 API Key 所属账号的[日志明细](https://icodeeasy.ai/dashboard/logs/)找回。

### 音乐生成与语音合成

| 模型 | Skill |
| --- | --- |
| Seed Audio 1.5 | [seed-audio-1-5-icodeeasy](seed-audio-1-5-icodeeasy/SKILL.md) |
| Suno V6 | [suno-v6-icodeeasy](suno-v6-icodeeasy/SKILL.md) |
| Suno V6 Wild | [suno-v6-wild-icodeeasy](suno-v6-wild-icodeeasy/SKILL.md) |
| Suno V6 Mini | [suno-v6-mini-icodeeasy](suno-v6-mini-icodeeasy/SKILL.md) |
| Qwen3 TTS Flash | [qwen3-tts-flash-icodeeasy](qwen3-tts-flash-icodeeasy/SKILL.md) |
| CosyVoice v3 Flash | [cosyvoice-v3-flash-icodeeasy](cosyvoice-v3-flash-icodeeasy/SKILL.md) |
| MiniMax Speech 2.8 HD | [speech-2-8-hd-icodeeasy](speech-2-8-hd-icodeeasy/SKILL.md) |
| ElevenLabs Eleven v3 | [eleven-v3-icodeeasy](eleven-v3-icodeeasy/SKILL.md) |
| ElevenLabs Eleven v4 | [eleven-v4-icodeeasy](eleven-v4-icodeeasy/SKILL.md) |
| ElevenLabs Multilingual v2 | [eleven-multilingual-v2-icodeeasy](eleven-multilingual-v2-icodeeasy/SKILL.md) |
| ElevenLabs Sound Effects v3 | [elevenlabs-sfx-v3-icodeeasy](elevenlabs-sfx-v3-icodeeasy/SKILL.md) |

下面的命令会安装或更新音乐、语音和音效 Skill 及 ElevenLabs 共用脚本。

```bash
(
  skills_dir="${ICODEEASY_SKILLS_DIR:-$HOME/.codex/skills}"
  update_dir=$(mktemp -d) || exit 1
  trap 'rm -rf "$update_dir"' EXIT
  set -- elevenlabs-audio-icodeeasy suno-v6-icodeeasy suno-v6-mini-icodeeasy \
         suno-v6-wild-icodeeasy seed-audio-1-5-icodeeasy speech-2-8-hd-icodeeasy \
         qwen3-tts-flash-icodeeasy cosyvoice-v3-flash-icodeeasy elevenlabs-sfx-v3-icodeeasy \
         eleven-v3-icodeeasy eleven-v4-icodeeasy eleven-multilingual-v2-icodeeasy
  curl -fL https://github.com/icodeeasyai/skills/archive/refs/heads/main.tar.gz -o "$update_dir/skills.tar.gz" &&
  tar -xzf "$update_dir/skills.tar.gz" -C "$update_dir" || exit 1
  for skill_name do
    test -f "$update_dir/skills-main/$skill_name/SKILL.md" || exit 1
  done
  for skill_name do
    mkdir -p "$skills_dir/$skill_name" &&
    cp -R "$update_dir/skills-main/$skill_name/." "$skills_dir/$skill_name/" || exit 1
  done
)
```

音频 Skill 使用 `ICODEEASY_API_KEY`，默认保存到项目的 `out/audio/`。

- 用 `$seed-audio-1-5-icodeeasy` 按时间标记生成对白、环境声和音效。
- 用 `$suno-v6-icodeeasy 生成一首没有人声的轻爵士` 提交音乐任务。中断后可以用原任务 ID 继续查询和下载。
- 用 `$qwen3-tts-flash-icodeeasy 用 Cherry 朗读这段文案` 合成语音。各模型支持的音色和格式见对应 Skill。
- 用 `$elevenlabs-sfx-v3-icodeeasy 生成一段 5 秒的屋檐雨声` 生成音效。
