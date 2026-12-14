# 泽西童学 · Midjourney 图片与 Seedance 视频 API 示例

[![四种构图，五秒试镜。查看图片和视频的计费示例](cover.jpg)](https://zexitongxue.com/docs/image-video-api.html?utm_source=github&utm_medium=readme&utm_campaign=image_video_api)

[在线试算费用](https://zexitongxue.com/docs/image-video-api.html?utm_source=github&utm_medium=readme&utm_campaign=image_video_api#examples) · [开发文档](https://zexitongxue.com/docs/) · [打开画布 3](https://zexitongxue.com/canvas3/) · [注册](https://zexitongxue.com/register)

给短片试一个清晨的开场。先用 Midjourney 看四种构图，再用 Seedance 单独试一段五秒推镜。两个示例分别使用文字提示词，可以独立运行。

| 示例 | 返回结果 | 示例费用 | 密钥分组 |
| --- | --- | ---: | --- |
| [Midjourney Imagine](https://zexitongxue.com/docs/midjourney-api.html) | 一张包含四个候选的四宫格 | ¥0.40 / 次 | 默认或影视 |
| [Seedance 2.0 Mini](https://zexitongxue.com/docs/seedance-select.html) | 480p、16:9、无参考视频的 5 秒短片 | ¥0.116 × 5 = ¥0.58 | `seedance-select` |

按上述条件各生成一次，合计 **¥0.98**。视频按实际成片秒数结算。价格和权限以[模型广场](https://zexitongxue.com/pricing)中对应分组为准。

## 先在本地看请求

下载 [example.py](example.py)，使用 Python 3.10 或更高版本，在文件所在的目录运行。仅使用标准库。以下两条命令只打印请求地址和 JSON，无需账号。

```bash
python example.py mj
python example.py video
```

给图片换个构图，或给视频换种运镜方式。

```bash
python example.py mj --prompt "晨雾中的山村，溪边一座木桥，远景 --ar 16:9"
python example.py video --prompt "镜头沿着溪水向前移动，穿过薄雾，一座木桥出现在画面中央。"
```

## 创建一次任务

在[密钥管理](https://zexitongxue.com/console/token)选择上表中的分组，创建站内 API 密钥。将密钥放入当前终端的 `ZEXI_API_KEY` 环境变量。以下方式在输入时隐藏字符，密钥也不会写入命令历史。

**PowerShell 7**

```powershell
$env:ZEXI_API_KEY = Read-Host "ZEXI_API_KEY" -MaskInput
```

**Bash**

```bash
read -rs -p "ZEXI_API_KEY " ZEXI_API_KEY
export ZEXI_API_KEY
```

**加上 `--submit` 会实际创建计费任务。** 选择与当前密钥分组对应的一条命令运行。切换模型前请切换到相应分组的密钥。

```bash
python example.py mj --submit
```

```bash
python example.py video --submit
```

脚本只提交一次，随后打印含有任务 ID 的续查命令，每隔 5 秒查询进度，最多查询 60 次。成功后会给出下载地址。请使用创建任务的同一密钥，通过 HTTP 请求头 `Authorization: Bearer <密钥>` 获取文件。

## 查询已有任务

将 `TASK_ID` 换成上一步的站内任务 ID。`--task-id` 只查询进度，可以在终端断开后继续使用。遇到超时且没拿到任务 ID 时，先核对站内任务记录，避免重复生成。

```bash
python example.py mj --task-id TASK_ID
python example.py video --task-id TASK_ID
```

| 接口 | 创建任务 · POST | 查询进度 · GET | 下载结果 · GET |
| --- | --- | --- | --- |
| 图片 | `/mj/submit/imagine` | `/mj/task/{id}/fetch` | `/mj/image/{id}` |
| 视频 | `/v1/videos` | `/v1/videos/{id}` | `/v1/videos/{id}/content` |

服务地址为 `https://zexitongxue.com`。Midjourney 示例使用本站兼容接口，返回原生四宫格，放大和变体另见[动作说明](https://zexitongxue.com/docs/midjourney-api.html)。视频使用 `seedance-select-mini`，调整分辨率或使用参考视频前可查看[分档价格](https://zexitongxue.com/docs/seedance-select.html)。
