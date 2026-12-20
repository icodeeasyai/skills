---
name: grok-imagine-1-5-video-icodeeasy
description: Generate video with Grok Imagine 1.5 Video (grok-imagine-1.5-video) on iCodeEasy. Use for text or up to seven unordered reference images when this model is requested, or when invoking $grok-imagine-1-5-video-icodeeasy.
---

# Grok Imagine 1.5 Video · iCodeEasy

固定使用 `grok-imagine-1.5-video`。同时安装 `icodeeasy-video-generations`，将 [grok_imagine_1_5_video.py](../icodeeasy-video-generations/scripts/grok_imagine_1_5_video.py) 解析为安装后的绝对路径，在用户项目目录执行。

支持文生视频，也可重复传入 `--reference-image HTTPS_URL` 提供 1–7 张无顺序参考图。图片没有首尾帧角色。此模型不支持生成音频。

分辨率可选 `480p`、`720p`，时长为 6–30 秒，画幅可选 `16:9`、`9:16`、`1:1`、`3:2`、`2:3`。默认 480p、9:16、6 秒。

先离线预检。实际提交前把示例地址替换为可公开访问的 HTTPS 素材地址。用户授权付费生成后，创建输出目录并将 `--dry-run` 替换为 `--confirm-paid`。

```bash
python3 /absolute/path/to/icodeeasy-video-generations/scripts/grok_imagine_1_5_video.py --json run \
  --prompt "云层掠过峡谷，镜头从谷底缓慢升高" --ratio 16:9 --duration 6 \
  --reference-image https://example.com/canyon.jpg \
  --dry-run --output ./out/canyon.mp4
```

从 `ICODEEASY_API_KEY` 读取凭据。保留任务 ID 和幂等键，提交结果不明时沿用同一请求和原幂等键。已有任务用 [video_task.py](../icodeeasy-video-generations/scripts/video_task.py) 的 `poll TASK_ID --wait` 或 `download TASK_ID --output PATH` 恢复。交付实际型号和本地视频绝对路径。详见 [认证和任务恢复](../icodeeasy-video-generations/references/api.md)。

[查看价格](https://icodeeasy.ai/models/grok-imagine-1-5-video/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [在线试用](https://icodeeasy.ai/models/grok-imagine-1-5-video/?utm_source=icodeeasy_skills&utm_medium=owned#playground) · [API 参数](https://icodeeasy.ai/docs/model-grok-imagine-1-5-video/?utm_source=icodeeasy_skills&utm_medium=owned)
