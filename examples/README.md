# 雨窗咖啡馆

[English](README.en.md) · [返回 Skills](../README.md)

用蓝陶杯做一张封面、一个六秒镜头、一段循环雨声和一件独立 3D 道具。先用真实脚本预览四个请求，再检查尺寸、时长和计费选项。整个项目只在本地拼装 JSON，无需 Key 或第三方 Python 包，也不会生成媒体文件。

## 运行

下载[完整仓库](https://github.com/icodeeasyai/skills/archive/refs/heads/main.tar.gz)，解压后在包含 `examples` 的根目录运行以下命令。需要 Python 3.10 或更新版本。安装单个 Skill 时不会包含这个项目。

```bash
python3 examples/preview.py
```

输出中每个字段对应一份请求体。下表列出默认结果和可以提前排查的问题。

| 字段 | 调用的 Skill | 核对项 |
| --- | --- | --- |
| `image` | [Image 2.6 Sunburst](../image26-sunburst-icodeeasy/SKILL.md) | `aspect_ratio` 为 `16:9`，单张 1K PNG |
| `video` | [Seedance 2.5 Flash](../seedance-2-5-flash-icodeeasy/SKILL.md) | `ratio` 与封面一致，480p，`duration` 为 6，视频自带音轨，可在剪辑时混入下方的雨声 |
| `audio` | [ElevenLabs Sound Effects v3](../elevenlabs-sfx-v3-icodeeasy/SKILL.md) | `duration_seconds` 与视频时长相同，`loop` 为真 |
| `mesh` | [混元 3D 3.6](../hunyuan-3d-3-6-icodeeasy/SKILL.md) | 提示词只描述杯子。保持 `texture: false`，默认的 `Normal` 模式会生成 4K 贴图 |

## Geometry

```bash
python3 examples/preview.py geometry
python3 examples/preview.py geometry --flash
```

第一条使用混元 3D 3.6，第二条保留相同的输入和参数，改用[混元 3D 3.6 Flash](../hunyuan-3d-3-6-flash-icodeeasy/SKILL.md)。用 `python3 examples/preview.py mesh --flash` 可预览 Flash 文生带贴图模型的请求。请按 [Flash API 指南](https://icodeeasy.ai/docs/hy-3d-3-6-flash/?utm_source=icodeeasy_skills&utm_medium=owned)单独查询 `hy-3d-3.6-flash` 的报价。

要从照片生成不带贴图的杯子模型，将 `options.generate_type` 设为 `Geometry`，保持 `texture: false`。示例只传一张图片，不传 `prompt`。目标面数 `options.face_count` 设为 100,000，可填 1,000 至 2,000,000 的整数，默认 2,000,000，调整面数不加价。

预览不会下载图片。报价和提交前，把 `example.com` 占位地址换成自己图片的公网 HTTPS 地址。使用本地 PNG 或 JPEG 时，删除 `image_url`，在共享 3D 脚本的报价和生成命令中都加上 `--image-file`。按 [API 指南](https://icodeeasy.ai/docs/hy-3d-3-6/?utm_source=icodeeasy_skills&utm_medium=owned)使用 `image` 模式报价。

## 改成竖屏短片

```bash
python3 examples/preview.py --ratio 9:16 --seconds 8
python3 examples/preview.py mesh
```

第一条同时更新图片和视频的画幅、视频和音效的时长。第二条只打印道具请求。可在 [preview.py](preview.py) 里把 `SUBJECT` 换成另一件道具。图片、视频和 3D 共用文字描述，实际生成的造型可能不同。若要固定首帧，先准备好图片，再按视频 Skill 的参考图要求操作。

## 做一次只改型号的对照

```bash
python3 examples/preview.py compare --ratio 1:1
python3 -m unittest discover -s tests -p test_examples.py
```

如果继续生成图片，可逐张检查杯把和雨窗是否完整。对比输出中的 `sunburst` 和 `flare`。自动检查会移除 `model` 再逐字段比对，确保两个请求的提示词、尺寸、数量和格式完全相同。预览脚本没有付费开关，运行时间只反映本地组装速度。

## 对比同一句双语旁白

```bash
python3 examples/speech.py
```

脚本按顺序打印 Eleven Multilingual v2、v3 和 v4 的三份请求体，只有 `model` 不同。三者都用 Rachel 朗读同一段英中文本，输出格式均为 MP3。预览只组装请求，不会合成音频。

实际生成需要另行确认费用并按对应 Skill 操作。可先试听[同一句旁白的三份录音](https://icodeeasy.ai/docs/model-comparison/?utm_source=icodeeasy_skills&utm_medium=owned)，复测时记录每款模型的计费字符数、完整文件下载耗时和实际扣费。对于需要幂等键的任务，每个新任务使用新键，同一任务重试时保留原键和请求体。不要把 Key、任务标识或私有下载链接提交到仓库。
