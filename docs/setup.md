# 使用前注意事项

[回到首页](../README.md)　[基础提示词](prompts.md)　[视觉规范](visual-rules.md)

第一次跑这套 Skill，我建议在电脑上用能读写项目文件、运行终端命令的 Codex，先做一句带原声的样片。只读参考、看构图时，可以先跳过渲染环境的配置。

## 选模型和 Agent

| 任务 | 我的建议 |
| --- | --- |
| 复现人物出场、透视、镜头衔接等复杂动作 | 这期我使用 GPT-6.3 Astra。模型列表里能选到时，可以优先试它。 |
| 拆分台词、写分镜、修改字幕、调时间 | 可以从 GPT-6.2 Sol 开始。模型和推理选项以自己账号可见的为准。 |
| 把动画真正做成 MP4 | 在桌面端选 Codex，打开本地项目，允许它在项目内读取素材、写工程和运行渲染命令。熟悉终端也可以使用 Codex CLI。 |

选择模型时可以参考 [OpenAI 的模型指南](https://developers.openai.com/api/docs/guides/model-selection)。打开本地文件夹的方法见 [Codex 快速开始](https://developers.openai.com/codex/quickstart)。

## 先把目录放对

下载解压后，找到同一层有 `skills/`、`docs/` 和 `README.md` 的目录，从这里打开项目。三个 Skill 保持同级，保留各自的子目录和英文名。

- 先试用。直接复制[基础提示词](prompts.md)，用文件路径指定要读取的 `SKILL.md`，无需先做全局安装。
- 经常用。可把这三个 Skill 的完整文件夹并排复制到自己项目的 `.agents/skills/`。应能找到 `.agents/skills/video-style-distiller/SKILL.md`。安装后可按名称调用。若列表没有刷新，重启 Codex。详见 [Skills 官方说明](https://learn.chatgpt.com/docs/build-skills)。

## 电脑上需要什么

本期在 Apple 芯片的 Mac 上完成，本地工程使用 Node.js 24、Remotion 4.0.548。这个版本组合供排查差异时参考。其他系统没有随本期逐一实测。

| 要做的事 | 需要准备 |
| --- | --- |
| 拆解口播与动作 | 可读取的本地视频。带 SRT 会更方便。精确到某个字时，还要听原声或用能标注字词时间的转写工具。 |
| 运行包里的媒体检测脚本 | Python 3.8 或更高版本、FFprobe。需要完整解码或测量音量时再用 FFmpeg。 |
| 制作和渲染动画 | Node.js、npm 或 pnpm、React、React DOM、同版本的 remotion 和 @remotion/cli、可用的渲染浏览器及中文字体。首次安装依赖或下载浏览器可能需要联网。 |

仓库没有捆绑这些运行环境、语音转写模型、原片或现成的视频工程。已有工程优先使用现有依赖。新项目可参考 [Remotion 工程配置](https://www.remotion.dev/docs/) 和[渲染浏览器说明](https://www.remotion.dev/docs/renderer/ensure-browser)。

## 先让 Codex 检查环境

```text
请先只检查环境。确认本项目 skills 里的三个 SKILL.md 及其引用文件均可读取。检查 input/ 中有哪些素材，是否可以读取画面、音频和字幕，能否核对关键动词的时间。检查 Node.js、包管理器、Python、FFprobe、FFmpeg、Remotion 工程依赖和渲染浏览器。按「已可用、缺少、只在特定步骤需要」列出结果。不要改动原始素材，也不要上传任何文件。
```

## 卡住时先看这里

- 只收到一份文字方案。确认 Agent 可以执行命令，并在任务中写清“请实际渲染并返回 MP4 文件路径”。
- 只能看到字幕，没法确定起音。先导入可播放的原声，或给出已核对的关键词时间。只有整句字幕时保留误差说明。
- 本地能播放，导出时看不到中文。检查渲染浏览器所在环境有没有安装目标中文字体。
- 渲染报错。先确认当前目录中的 package.json 和依赖，再让 Codex 分别检查浏览器能否启动、媒体文件能否读取、输出目录能否写入。
