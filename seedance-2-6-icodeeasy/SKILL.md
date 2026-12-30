---
name: seedance-2-6-icodeeasy
description: Generate videos with Seedance 2.6 (doubao-seedance-2-6) on iCodeEasy using text, opening and closing frames, or image and video references. Use when this model is requested or invoking $seedance-2-6-icodeeasy.
---

# Seedance 2.6 · iCodeEasy

固定使用 `doubao-seedance-2-6`。同时安装 `icodeeasy-video-generations`，将 [doubao_seedance_2_6.py](../icodeeasy-video-generations/scripts/doubao_seedance_2_6.py) 解析为安装后的绝对路径，从用户项目目录执行。

默认 720p、9:16、4 秒，支持 `720p`、`1080p`、`4K` 和 4–30 秒。画幅可选 `16:9`、`4:3`、`1:1`、`3:4`、`9:16`、`21:9`、`adaptive`。

新任务无需指定音轨参数。旧命令仍可传 `--no-generate-audio`（`generate_audio=false`），视频始终有声，按有声价计费。

- 帧引导使用 `--first-frame HTTPS_URL`，可再加 `--last-frame HTTPS_URL`。省略 `--ratio` 或选 `adaptive`，输出跟随首帧。
- 普通参考模式可重复传入 `--reference-image HTTPS_URL` 和 `--reference-video HTTPS_URL`，最多 2 张图、10 段视频，每段 2–30 秒，合计最多 30 秒。支持单独使用普通参考图，不与首尾帧混用。使用参考视频时，输入视频时长也参与计费。

实际提交时将示例地址替换为公开可访问的 HTTPS 素材地址。

先离线预检。获得付费生成授权后，创建输出目录并将 `--dry-run` 替换为 `--confirm-paid`。

```bash
python3 /absolute/path/to/icodeeasy-video-generations/scripts/doubao_seedance_2_6.py --json run \
  --prompt "参考 @Video1 的镜头运动，沿山脊缓慢升高" --resolution 1080p \
  --reference-video https://example.com/ridge.mp4 --ratio 16:9 --duration 6 \
  --dry-run --output ./out/ridge.mp4
```

从 `ICODEEASY_API_KEY` 读取凭据。保留任务 ID 和幂等键，提交结果不明时沿用同一请求和原幂等键。已有任务用 [video_task.py](../icodeeasy-video-generations/scripts/video_task.py) 的 `poll TASK_ID --wait` 或 `download TASK_ID --output PATH` 恢复。交付实际型号和本地视频绝对路径。详见 [认证和任务恢复](../icodeeasy-video-generations/references/api.md)。

[查看价格](https://icodeeasy.ai/models/doubao-seedance-2-6/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [在线试用](https://icodeeasy.ai/models/doubao-seedance-2-6/?utm_source=icodeeasy_skills&utm_medium=owned#playground) · [API 参数](https://icodeeasy.ai/docs/model-doubao-seedance-2-6/?utm_source=icodeeasy_skills&utm_medium=owned)
