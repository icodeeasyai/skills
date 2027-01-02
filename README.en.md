# Ice Skills

Agent Skills for Codex and Claude Code, sharing the same model instructions and scripts.

中文版本: [README.md](README.md)

## Quick install

Paste this into Codex or Claude Code.

```text
Follow the README to install the skills from https://github.com/icodeeasyai/skills for the client I’m using.
```

## Installation directory and invocation

Choose an installation directory in your current terminal, then run the relevant installation command below. The commands use `curl` and `tar` and place model skills and shared scripts under the same directory.

| Client | Installation directory | Chat invocation |
| --- | --- | --- |
| Codex, existing installation from this repository | `~/.codex/skills/` | `$seedance-2-5-flash-icodeeasy` |
| Codex, new installation | `~/.agents/skills/` | `$seedance-2-5-flash-icodeeasy` |
| Claude Code | `~/.claude/skills/` | `/seedance-2-5-flash-icodeeasy` |

Existing Codex users can run the commands below directly. They default to updating `~/.codex/skills/`. If you already installed under `~/.agents/skills/`, keep selecting that directory. Keep one installation per client to avoid discovering duplicate skill names.

For a new Codex installation, run this in your current terminal:

```bash
export ICODEEASY_SKILLS_DIR="$HOME/.agents/skills"
```

For Claude Code, run this in your current terminal:

```bash
export ICODEEASY_SKILLS_DIR="$HOME/.claude/skills"
```

To return to the older Codex installation directory, set `ICODEEASY_SKILLS_DIR="$HOME/.codex/skills"`. Restart your client and begin a new chat after installation or updates. The `$skill-name` examples below use Codex syntax. In Claude Code, use `/skill-name` with the same generation request.

## Preview requests offline

Run these commands from the repository root with Python 3. Each prints a request without sending it. No key is needed. Review the model and billable settings before requesting generation.

| Example | Model resources |
| --- | --- |
| Image 2.6 Sunburst · 1K PNG | [Pricing](https://icodeeasy.ai/en/models/gpt-image-2-6-sunburst/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [API reference](https://icodeeasy.ai/en/docs/model-gpt-image-2-6-sunburst/?utm_source=icodeeasy_skills&utm_medium=owned) · [Try online](https://icodeeasy.ai/en/models/gpt-image-2-6-sunburst/?utm_source=icodeeasy_skills&utm_medium=owned#playground) |
| Seedance 2.5 Flash · 6 s | [Pricing](https://icodeeasy.ai/en/models/doubao-seedance-2-5-flash/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [API reference](https://icodeeasy.ai/en/docs/model-doubao-seedance-2-5-flash/?utm_source=icodeeasy_skills&utm_medium=owned) · [Try online](https://icodeeasy.ai/en/models/doubao-seedance-2-5-flash/?utm_source=icodeeasy_skills&utm_medium=owned#playground) |
| ElevenLabs Sound Effects v3 · 5 s | [Pricing](https://icodeeasy.ai/en/models/elevenlabs-sfx-v3/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [API reference](https://icodeeasy.ai/en/docs/elevenlabs-sfx-v3/?utm_source=icodeeasy_skills&utm_medium=owned) |

```bash
python3 icodeeasy-image-generations/scripts/generate_image26.py generate --base-url https://api.icodeeasy.ai --model gpt-image-2.6-sunburst --prompt "Blue ceramic cup by a rainy window" --json --dry-run
python3 icodeeasy-video-generations/scripts/doubao_seedance_2_5_flash.py --json run --prompt "Slow push toward a steaming blue cup by a rainy window" --ratio 16:9 --duration 6 --output ./out/cup.mp4 --dry-run
python3 elevenlabs-audio-icodeeasy/scripts/generate_audio.py --model elevenlabs-sfx-v3 --text "Soft rain tapping against a window" --duration-seconds 5 --loop --dry-run
```

Build a [rainy café scene](examples/README.en.md) with a still, a short video, a rain loop and a 3D prop. Run `python3 examples/preview.py` from the full repository to check timing and framing offline. Listen to three recordings and reproduce the request bodies in the [speech cost and latency comparison](https://icodeeasy.ai/en/docs/model-comparison/?utm_source=icodeeasy_skills&utm_medium=owned).

Preview [a Hunyuan 3D 3.6 Geometry request from one image](examples/README.en.md#geometry) offline with `python3 examples/preview.py geometry`. Check [pricing](https://icodeeasy.ai/en/models/hy-3d-3-6/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) and the [API reference](https://icodeeasy.ai/en/docs/hy-3d-3-6/?utm_source=icodeeasy_skills&utm_medium=owned) before submitting your own image.

Run `python3 examples/preview.py geometry --flash` to preview the same request with Hunyuan 3D 3.6 Flash. Check [Flash pricing](https://icodeeasy.ai/en/models/hy-3d-3-6-flash/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) and the [Flash API reference](https://icodeeasy.ai/en/docs/hy-3d-3-6-flash/?utm_source=icodeeasy_skills&utm_medium=owned).

## Skills

### Image generation

Choose a skill by model and output format, then describe the result you want.

| Model and output | Skill |
| --- | --- |
| Image 2 | [image2-icodeeasy](image2-icodeeasy/SKILL.md) |
| Image 2.5 static images | [Flare](image25-flare-icodeeasy/SKILL.md) · [Sunburst](image25-sunburst-icodeeasy/SKILL.md) |
| Image 2.6 static images | [Flare](image26-flare-icodeeasy/SKILL.md) · [Sunburst](image26-sunburst-icodeeasy/SKILL.md) |
| Image 2.6 GIF | [Flare](image26-gif-flare-icodeeasy/SKILL.md) · [Sunburst](image26-gif-sunburst-icodeeasy/SKILL.md) |
| Image 2 Original | [image2-original-icodeeasy](image2-original-icodeeasy/SKILL.md) |
| Image 2.5 Original static images | [Flare](image25-flare-original-icodeeasy/SKILL.md) · [Sunburst](image25-sunburst-original-icodeeasy/SKILL.md) |
| Image 2.6 Original static images | [Flare](image26-flare-original-icodeeasy/SKILL.md) · [Sunburst](image26-sunburst-original-icodeeasy/SKILL.md) |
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

Try `$image26-sunburst-icodeeasy create a coffee cup product photo` or `$image26-gif-flare-icodeeasy create a looping GIF of a swaying lantern`. The skills wait for completion, download the result, and display it. Include a reference image when requesting a static edit.

For the existing Image 2.6 variants, each successful PNG costs ¥0.0833 at 1K, ¥0.294 at 2K, or ¥0.392 at 4K. Flare uses Ext for 2K and 4K PNGs. Sunburst uses Ext for 1K, 2K, and 4K PNGs. Use PNG, JPEG, or WebP reference images at 2K and 4K.

The existing 2.6 text-only GIF endpoints use Ext at a standard price of ¥0.0833 per successful result. GIFs with references use Original and are billed by actual usage. The model sets frame count, timing, and dimensions.

Use `$image26-sunburst-original-icodeeasy create a harbor watercolor` for an Original PNG or `$image26-gif-flare-original-icodeeasy create a looping GIF of a swaying lantern` for an Original GIF. All five Original models are billed by actual usage.

Both Gemini Nano Banana 3 versions support 1K, 2K, 4K and 8K text-to-image generation and single-image edits at 1K. Ext returns a square JPEG at a fixed price per resolution. Try `$gemini-nano-banana-3-ext-icodeeasy paint a lighthouse by the sea`. Original keeps its existing aspect ratio for each resolution and supports transparent PNGs at 1K and 8K.

Install or update all image and GIF skills and their shared scripts. The command replaces existing files after a successful download and extraction.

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

After updating an older installation, you can remove just the `SKILL.md` files from `image25-icodeeasy`, `image26-icodeeasy`, `image26-gif-icodeeasy`, `seedream-icodeeasy`, `flux-icodeeasy`, and `novelai-icodeeasy` under your selected installation directory. You can keep any other files in those directories. Restart your client to refresh the skill list.

Configure the API key, then invoke the desired skill in a new chat.

```bash
export OPENAI_API_KEY="<your-api-key>"
```

Authentication also supports `ANTHROPIC_AUTH_TOKEN`. Generated images and downloads belong in the project’s `out/images/`. Treat long-lived result URLs as sensitive.

For the NovelAI skills, set `ICODEEASY_API_KEY` to your iCodeEasy API key.

The general [icodeeasy-image-generations](icodeeasy-image-generations/SKILL.md) skill defaults to Image 2 when you leave the model unspecified. If you ask for Image 2.5 or 2.6 without naming a variant, it uses Flare for that version.

#### Local pixel art cleanup with Pixel Snap

Every still image skill supports this optional step. Ask “Use Pixel Snap to align the grid in this pixel art and keep the original.” Existing images are processed locally. Ordinary image generation skips this step.

The image installer above includes the [script and usage guide](icodeeasy-image-generations/SKILL.md#pixel-snap). For manual installation, copy the whole `icodeeasy-image-generations` directory. Use Node.js 20 or newer. No npm packages, network access or API key are required for cleanup. Replace the paths with files in your project.

```bash
node "${ICODEEASY_SKILLS_DIR:-$HOME/.codex/skills}/icodeeasy-image-generations/scripts/pixel_snap.mjs" \
  ./out/images/source.png ./out/images/source-snap.png
```

Use a still PNG, JPEG or WebP up to 100 MiB, with 3–10000 pixels per side and at most 18,000,000 pixels in total. For larger images such as 8K, resize a copy locally first. WebP and JPEG files with EXIF use a local ImageMagick (`magick`) installation for automatic orientation and conversion. If unavailable, export a correctly oriented PNG first.

Choose a new PNG filename for the result. The output may be smaller. Pixel Snap detects grid spacing automatically and uses 16 colors by default. Append `--colors 32` to change the palette size or `--pixel-size 8` for an eight-pixel grid in the source.

### 3D and video generation

New Seedance 2.x videos always include audio. Older commands using `--no-generate-audio` still work and use the same rate as videos with audio. Seedance 1.5 Pro still supports silent video.

| Model | Skill |
| --- | --- |
| Hunyuan 3D 3.6 | [hunyuan-3d-3-6-icodeeasy](hunyuan-3d-3-6-icodeeasy/SKILL.md) |
| Hunyuan 3D 3.6 Flash | [hunyuan-3d-3-6-flash-icodeeasy](hunyuan-3d-3-6-flash-icodeeasy/SKILL.md) |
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
| MiniMax H3 video | [minimax-h3-icodeeasy](minimax-h3-icodeeasy/SKILL.md) |

The [general 3D skill](icodeeasy-3d-generations/SKILL.md) supports generation, quotes, task recovery and 10 operations, including rigging and format conversion. The [shared video skill](icodeeasy-video-generations/SKILL.md) provides submission, polling and downloads. See [video inputs](icodeeasy-video-generations/references/api.md#reference-media) to choose between public URLs and uploaded assets.

Install or update the model skills and their shared scripts with the command below.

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

Hunyuan 3D 3.0, 3.1, Express and the separate Hunyuan texture, retopology and UV operations are retired. Use 3.6 or 3.6 Flash for new generations. To [recover existing tasks](icodeeasy-3d-generations/SKILL.md#恢复原任务), use the original task ID or idempotency key. After updating, you can move the old `hunyuan-3d-3-0-icodeeasy`, `hunyuan-3d-3-1-icodeeasy` and `hunyuan-3d-express-icodeeasy` directories outside the installation directory and restart the client to hide those entries.

Kling Video O1, Kling 2.6 and Kling 2.6 Motion Control are retired. Use the original task ID to [check status and download results](icodeeasy-video-generations/references/api.md#recover-a-task). After updating, remove just the `SKILL.md` files in `kling-video-o1-icodeeasy`, `kling-v2-6-icodeeasy` and `kling-v2-6-motion-control-icodeeasy` under your installation directory and restart your client to hide the old entries.

If you installed the previous release, you can remove the old `SKILL.md` files from the `hunyuan-3d-icodeeasy`, `tripo-3d-icodeeasy`, and `seedance-icodeeasy` directories under your selected installation directory. Restart your client to use the entries in the table.

Set your iCodeEasy account API key in its own environment variable.

```bash
export ICODEEASY_API_KEY="<your-api-key>"
```

Try `$hunyuan-3d-3-6-icodeeasy create a textured blue ceramic cup as a GLB` or `$seedance-2-5-flash-icodeeasy create a six-second video of morning mist on a lake`. Creating a task incurs charges. Use `--confirm-paid` after the user authorizes the call. Use `--dry-run` to inspect a request or `quote` to check the current price of a 3D request.

For each paid 3D purchase, save a unique idempotency key and set `max_price_rmb` to the positive RMB amount the user approved. Pass `--confirm-paid --max-price-rmb "$max_price_rmb" --idempotency-key "$task_key"` to `create` or `run`. If the price changes, confirm the original purchase was never accepted before requesting a new quote and approval.

If a submission is interrupted before you receive a task ID, check the original key with `lookup --idempotency-key "$task_key"`. The first submission can still succeed after a `404` lookup or a `409 price_changed` on retry. Keep checking the original key. If the CLI reports HTTP `503` with `task.status` set to `completed`, the task has already been billed. Wait at least five seconds and query the same task for fresh links.

Spell out 3D command flags in full. Both `run --output PATH` and `download TASK_ID --output PATH` save the data, materials and textures referenced by a glTF or OBJ model. Use a separate directory per task and keep the files listed in `output` and `sidecars` together. If a file is missing or a name conflicts, [recover the existing download](icodeeasy-3d-generations/references/operations.md).

If polling or downloading is interrupted, keep the task ID and recover the same task. Completed videos are also available in the API key owner's [usage details](https://icodeeasy.ai/dashboard/logs/).

### Music generation and text-to-speech

| Model | Skill |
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

Install or update the music, speech, and sound effects skills and the shared ElevenLabs script.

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

The audio skills use `ICODEEASY_API_KEY` and save audio to the project's `out/audio/` by default.

- Use `$seed-audio-1-5-icodeeasy` for timed dialogue with sound effects and ambience.
- Try `$suno-v6-icodeeasy generate a mellow instrumental jazz track`. If interrupted, use the original task ID to resume polling and download the tracks.
- Try `$qwen3-tts-flash-icodeeasy read this script in the Cherry voice`. Check the model's skill for its supported voices and audio formats.
- Try `$elevenlabs-sfx-v3-icodeeasy make five seconds of rain falling on a roof` for a sound effect.
