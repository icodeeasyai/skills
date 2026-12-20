---
name: seed-audio-1-5-icodeeasy
description: Generate timed dialogue, background sounds, and effects from a text prompt with Seed Audio 1.5 (seed-audio-1.5) on iCodeEasy, or recover a prior Seed Audio task. Use when the user names this model or invokes $seed-audio-1-5-icodeeasy.
---

# Seed Audio 1.5

使用 [Seed Audio 脚本](scripts/seed_audio.py)，从用户项目目录按安装后的绝对路径运行。脚本固定使用 `seed-audio-1.5`，支持文字描述、台词与时间标记。参考音频、配音任务、Suno 歌词和版本参数均不支持。

## 准备与预检

```bash
python3 /absolute/path/to/seed-audio-1-5-icodeeasy/scripts/seed_audio.py run \
  --prompt '雨滴轻敲窗户。用轻柔的声音说 [0.5s:4s] “欢迎回家。”' \
  --speech-rate -5 --audio-format mp3 --output ./out/audio/rain.mp3 --dry-run
```

- `--prompt` 或 `--prompt-file` 二选一。文件为 UTF-8，提示词最多 10,000 个 Unicode 字符，完整 JSON 最多 64 KiB。
- `--audio-format` 默认 `mp3`，也可用 `wav`，输出文件后缀应与格式一致。省略 `--output` 时会按任务 ID 保存到 `out/audio/`。需要音频水印时加 `--watermark`。
- 可选整数参数 `--speech-rate` 和 `--loudness-rate` 范围为 −50 到 100，`--pitch-rate` 范围为 −12 到 12。

## 提交与恢复

离线预检无需密钥，查询价格请查看[价格页](https://icodeeasy.ai/models/seed-audio-1-5/?utm_source=icodeeasy_skills&utm_medium=owned#pricing)。用户要求生成并授权付费后，从环境读取 `ICODEEASY_API_KEY`，用 `--confirm-paid` 替换 `--dry-run`。`run` 提交一次并等待下载，`create` 只提交。记录请求、脚本打印的幂等键和任务 ID，勿输出或保存密钥。

提交未收到任务 ID 时，保留原请求，用原来的 `--idempotency-key KEY` 重试。收到任务 ID 后，用原账号查询，避免重复提交。将下例中的 `TASK_ID` 替换为实际的 `mus_` 任务 ID。

```bash
python3 /absolute/path/to/seed-audio-1-5-icodeeasy/scripts/seed_audio.py poll TASK_ID --wait
python3 /absolute/path/to/seed-audio-1-5-icodeeasy/scripts/seed_audio.py download TASK_ID
```

`poll` 默认查询一次，`--wait` 每 10 秒查询一次，默认最多等待 900 秒，可用 `--max-wait` 调整。`failed` 表示生成失败。`unknown` 时保留任务信息并核对提交结果。轮询超时或下载失败后，继续查询原任务。`download` 重新取回签名地址并匿名下载。交付本地音频绝对路径、实际型号和返回的 `cost_rmb`。短音频的计费时长可能超过播放时长。

[API 参数](https://icodeeasy.ai/docs/music-generation/?utm_source=icodeeasy_skills&utm_medium=owned) · [在线试用](https://icodeeasy.ai/models/seed-audio-1-5/?utm_source=icodeeasy_skills&utm_medium=owned#playground)
