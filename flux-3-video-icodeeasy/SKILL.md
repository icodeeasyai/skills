---
name: flux-3-video-icodeeasy
description: Generate videos with FLUX 3 Video (flux-3-video) on iCodeEasy using text, ordered keyframes, a source video, or draft enhancement. Use when this model is requested or invoking $flux-3-video-icodeeasy.
---

# FLUX 3 Video · iCodeEasy

固定使用 `flux-3-video`。同时安装 `icodeeasy-video-generations`，将 [flux_3_video.py](../icodeeasy-video-generations/scripts/flux_3_video.py) 解析为安装后的绝对路径，从用户项目目录执行。

文生、图生或视频输入时提供提示词。默认 `hd`、5 秒，可选 `fhd` 和 5–20 秒。默认画幅 `auto`，支持 `21:9`、`2:1`、`16:9`、`4:3`、`1:1`、`3:4`、`9:16`。音轨默认开启，可用 `--no-generate-audio` 关闭。

- 关键帧总数最多 10 张。用 `--first-frame`、可重复的 `--reference-image` 和 `--last-frame` 指定首帧、中间帧和尾帧，重复的中间帧会保留。指定尾帧时提供首帧。源视频用 `--reference-video`，仅一段 3–30 秒的素材。
- 生成草稿时加 `--draft` 且使用 `hd`。要增强已完成的同账号同型号草稿，用 `--source-task-id TASK_ID --resolution fhd` 替换提示词和所有素材、时长、画幅、草稿与音频选项。增强另行计费，先确认用户需要生成正片。

传入参考素材时先向 `POST /v1/videos/assets` 上传同账号素材。multipart 中先发 `kind=image` 或 `kind=video`，再发 `file`。将返回的 `id` 传给素材选项，不能直接传公网 URL。示例中的 `vasset_*` 需替换成实际素材 ID。

先离线预检。获得付费生成授权后，创建输出目录并将 `--dry-run` 替换为 `--confirm-paid`。

```bash
python3 /absolute/path/to/icodeeasy-video-generations/scripts/flux_3_video.py --json run \
  --prompt "从晨雾渐变到夕阳，沿海岸线平稳航拍" --draft \
  --first-frame vasset_dawn --reference-image vasset_noon --last-frame vasset_sunset \
  --dry-run --output ./out/coast.mp4
```

从 `ICODEEASY_API_KEY` 读取凭据。保留任务 ID 和幂等键，提交结果不明时沿用同一请求和原幂等键。已有任务用 [video_task.py](../icodeeasy-video-generations/scripts/video_task.py) 的 `poll TASK_ID --wait` 或 `download TASK_ID --output PATH` 恢复。交付实际型号和本地视频绝对路径。详见 [认证和任务恢复](../icodeeasy-video-generations/references/api.md)。

[查看价格](https://icodeeasy.ai/models/flux-3-video/?utm_source=icodeeasy_skills&utm_medium=owned#pricing) · [在线试用](https://icodeeasy.ai/models/flux-3-video/?utm_source=icodeeasy_skills&utm_medium=owned#playground) · [API 参数](https://icodeeasy.ai/docs/model-flux-3-video/?utm_source=icodeeasy_skills&utm_medium=owned)
