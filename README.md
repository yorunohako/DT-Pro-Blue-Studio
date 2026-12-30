# DT Pro Blue · Studio Blue 2

Studio Blue 2 重新安排了 darktable 暗房里的常用操作。左侧可直接切换曝光、曲线、分级和快照，右侧显示示波器与模块参数。照片仍由原生 darktable 显影，所有模块都可以搜索。

[查看原生界面](images/default.jpg) · [查看 Studio Blue 2](images/studio.jpg) · [安装](#install) · [恢复](#restore)

![同一张海岸 RAW 在 darktable 原生界面与 Studio Blue 2 中的对照](images/comparison.png)

<a name="install"></a>

## 安装

适用于 **Windows x64、darktable 5.8.0 和 Python 3.12 或更新版本**。需要启用 Lua 的 darktable 和默认用户配置。安装器只接受[已验证的可执行文件与配置库版本](tools/studio.py)。即使版本号相同，其他构建也可能无法安装。

1. 安装 [darktable](https://www.darktable.org/install/) 和 [Python](https://www.python.org/downloads/windows/)。确保在命令行能用 `py -3` 或 `python` 运行 Python。
2. 启动一次 darktable，打开一张照片进入暗房，然后正常退出。关闭所有 darktable 命令行工具。
3. 将 Studio Blue 2 的 ZIP 完整解压到一个可写目录，保留 `theme`、`tools` 和两个命令文件。双击 **Install.cmd**，等到窗口显示“已启用 Studio Blue”。
4. 重新启动 darktable。选中照片，按 `D` 进入暗房。左侧出现“快速调整”，右侧显示新的模块分组。

如果 darktable 装在其他位置，请在解压目录打开 PowerShell，运行以下两行。按提示填写**包含 bin 子目录**的安装目录，设置只对当前窗口有效。

```powershell
$env:DARKTABLE_HOME = Read-Host '输入 darktable 安装目录的完整路径'
.\Install.cmd
```

遇到同名布局、已有 `luarc`、快捷键占用或数据库锁时，安装器会中止。请先保留已有配置，按窗口提示检查冲突。不要删除数据库锁来强行安装。

## 暗房操作

| 左侧面板 | 快捷键 | 用途 |
| --- | --- | --- |
| 基本、曲线、混色 | `F6`、`F7`、`F8` | 打开快速访问、RGB 曲线或颜色均衡器 |
| 主控、分级 | `F9` | 打开 RGB 色彩平衡，用面板按钮切换参数页 |
| 模块组 | `F10`、`F12` | 查看已启用模块、搜索全部模块 |
| 示波器 | `Shift + 1` 至 `Shift + 5` | 依次切换直方图、波形、RGB 分量、矢量和双图 |
| 取快照、对比、换布局 | <kbd>Shift + &#92;</kbd>、<kbd>&#92;</kbd>、<kbd>Y</kbd> | 保存对比起点、对比最近快照、切换并排或分割 |

### 曲线与分级

| RGB 曲线 | RGB 色彩平衡 |
| --- | --- |
| [![曲线面板](images/curves.jpg)](images/curves.jpg) | [![分级面板](images/grading.jpg)](images/grading.jpg) |

### 快照对比

先点“取快照”，再调整照片。点“对比”查看变化，用“换布局”切换并排或分割显示。

![在同一张照片上并排核对快照和当前编辑](images/snapshots.jpg)

<a name="restore"></a>

## 恢复原界面

升级 darktable 前先恢复。关闭 darktable 及其命令行工具，在同一解压目录双击 **Restore.cmd**。如果安装时指定了 `DARKTABLE_HOME`，恢复时也在相同设置下运行 `.\Restore.cmd`。

安装器将备份保存在 `%LOCALAPPDATA%\DT-Studio\backups`。恢复完成前请保留它。若安装后改过主题、脚本或同名布局，请先另存改动，再按提示恢复。备份含个人配置和本地数据库，请勿公开分享。

## 第三方组件与开源协议

感谢 [DT Pro Blue](https://darktable.info/en/system-ui-2/darktable-themes-overview/darktable-themes-overview-2/) 和 [darktable](https://www.darktable.org/) 社区。Studio Blue 2 沿用原主题的版权声明，调整了界面配色、间距、图标和暗房布局。

| 用途 | 组件及许可 |
| --- | --- |
| 主题基础 | [DT Pro Blue 改版样式表](theme/Studio-Blue.css) · [GPL-3.0-or-later](COPYING.txt)，保留原作者 Aurélien Pierre 的版权声明 |
| 光台、暗房与照片显影 | [darktable 5.8.0](https://www.darktable.org/about/) · GPL-3.0-or-later。需另行安装 |
| 界面控件与主题加载 | [GTK 3](https://www.gtk.org/) · GNU LGPL，[GLib](https://docs.gtk.org/glib/) · LGPL-2.1-or-later，随 darktable 提供 |
| 快速调整、示波器与快照 | [Lua 5.4](https://www.lua.org/license.html) · MIT。面板脚本调用 darktable 自带的 Lua 接口 |
| 安装和恢复 | [CPython 3.12 或更新版本](https://docs.python.org/3/license.html) · PSF License 2 及历史许可。只使用标准库，无需安装额外的 Python 包 |
| 布局预设与备份 | Python 标准库的 `sqlite3` 模块调用 [SQLite](https://www.sqlite.org/copyright.html)，SQLite 核心为公有领域软件 |
| 截图与界面对照 | [RevelRAW](https://github.com/tellodaniel/revelraw-sample-raw-files) 收录的 Ricoh GR III 样片，raw.pixls.us #3115 · CC0-1.0 |

[主题许可全文](COPYING.txt) · [面板脚本](theme/studio.lua) · [安装与恢复脚本](tools/studio.py)

各项许可适用于对应组件。Studio Blue 2 是独立的界面改版，安装包中不含 darktable、Python 和 RAW 原件。
