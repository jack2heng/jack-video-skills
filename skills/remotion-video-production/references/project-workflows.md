# Remotion 项目调用

## 工程定位

- 在当前项目查找 package.json、锁文件、入口和 registerRoot 定义，确认 Composition ID、媒体路径、分辨率、帧率和时间范围。优先沿用可运行的脚本及其包管理器。
- 没有工程时，在用户指定的工作区新建独立项目。根据当前可用环境准备 Node.js、React、React DOM、Remotion 与 @remotion/cli。Remotion 系列依赖版本保持一致。用 TSX 入口注册根组件和 Composition。先确认浏览器、媒体解码和目标文字字体可用。不要依赖其他人的绝对路径、私人素材库或账号。
- 将用户同意使用的媒体置于项目 public 目录，在场景中用 staticFile 加载相对路径。原件保持只读。已有原声的视频和单独的人声轨只选一份播放。

## 时间与构图

- 读取新片的词级时间、剪辑点与动作记录。明确时钟属于参考片、源口播、成片还是局部场景。先将剪辑后的绝对起止时间分别换算成帧号，再扣掉场景起点。嵌套 Sequence 时不要重复减去偏移。
- 用 useCurrentFrame 驱动位置、缩放、路径和透明度。用 useVideoConfig 取得尺寸与帧率。禁止依赖墙钟、异步定时器和不可复现的随机输入。连续动作使用同一父组、统一时钟和可重复采样的轨迹。
- 按内容调整 width、height、fps、durationInFrames、SVG 视口与裁切。新的画幅重新安排人物、标题、字幕和图形的层级，保留准确长宽比及头部空间。最后一帧覆盖语音末尾与要求的停留。

## 预览与输出

- 先按项目脚本打开 Studio 检查动作。没有封装脚本时，从项目根调用本地 Remotion CLI 的 compositions、studio、render。以当前安装的命令帮助核对参数。渲染时依次传入已验证的工程入口、Composition ID 和新输出路径。
- 保证预览、短片和成片调用同一个场景实现。核验标题可读、交接连续、动作不抢跑、长句不截断、原声不重复、音效不压住口播。返修时检查前后镜头。
- 用 [媒体检测脚本](../../video-style-distiller/scripts/media_probe.py) 读取导出文件。需要 Python 3.8 或更高版本和 FFprobe，传入 --src 与成片路径。加 --decode 可用 FFmpeg 检查完整解码，--measure-audio 可测首条音轨。未安装时用实际可用的媒体工具核实，说明检查范围。检测结果与主观听感分开记录。
