<p align="center">
  <a href="images/studio.jpg"><img src="images/intro.jpg" width="100%" alt="DT Pro Blue · Studio Blue 2，适用于 Windows x64 的 darktable 5.8.0 暗房工作区"></a>
</p>

<p align="center">
  <strong><a href="https://github.com/yorunohako/DT-Pro-Blue-Studio/releases/download/v2.0.0/DT-Pro-Blue-Studio-2.0-Windows-x64.zip">下载 Studio Blue 2</a></strong>　·　<a href="#install">安装</a>　·　<a href="#compare">界面对照</a>　·　<a href="#keys">快捷键</a>　·　<a href="#restore">恢复原界面</a>
</p>

**Studio Blue 2** 基于 DT Pro Blue，重新安排了 darktable 的暗房面板。左侧选工具、取快照，右侧看波形、矢量和当前模块的参数。照片仍由 darktable 显影，按 <kbd>F12</kbd> 可以搜索全部模块。

<a name="install"></a>

## 安装

适用于 **Windows x64、darktable 5.8.0 和 Python 3.12 及以上版本**。请使用支持 Lua 的 darktable 和默认用户配置。

1. **准备暗房。** 安装 [darktable](https://www.darktable.org/install/) 和 [Python](https://www.python.org/downloads/windows/)。确认命令行能运行 `py -3` 或 `python`。打开一张照片进入暗房，然后正常退出，关闭所有 darktable 命令行工具。
2. **启用主题。** 将 [Windows 安装包](https://github.com/yorunohako/DT-Pro-Blue-Studio/releases/tag/v2.0.0) 完整解压到可写目录，保留 `theme`、`tools` 和两个命令文件。双击 **Install.cmd**，等窗口显示“已启用 Studio Blue”。
3. **检查界面。** 重新打开 darktable，选中照片，按 <kbd>D</kbd> 进入暗房。左侧出现“快速调整”，右侧显示新的模块分组。

<details>
<summary><strong>自定义安装位置与冲突处理</strong></summary>

如果 darktable 装在其他位置，请在解压目录打开 PowerShell，运行以下两行。按提示填写包含 `bin` 子目录的安装目录，设置只对当前窗口有效。

```powershell
$env:DARKTABLE_HOME = Read-Host '输入 darktable 安装目录的完整路径'
.\Install.cmd
```

安装器会核对[程序文件和配置库版本](tools/studio.py)。即使版本号相同，其他构建也可能无法安装。遇到同名布局、已有 `luarc`、快捷键占用或数据库锁时，安装器会中止。请保留已有配置，按窗口提示检查冲突。不要删除数据库锁来强行安装。

</details>

<a name="compare"></a>

## 界面对照

同一张 RAW、相同的窗口尺寸。留意左侧的快速调整面板，以及右上角同时显示的波形和矢量示波器。

<p align="center">
  <a href="images/comparison.png"><img src="images/comparison.png" width="100%" alt="左图为 darktable 原生灰色界面，右图为 Studio Blue 2。两边使用同一张海岸照片"></a>
</p>
<p align="center"><a href="images/default.jpg">原生界面原图</a>　·　<a href="images/studio.jpg">Studio Blue 2 原图</a></p>

### 曲线与分级

按 <kbd>F7</kbd> 打开 **RGB 曲线**，调整画面明暗。点左侧的 **分级**，直接进入 RGB 色彩平衡的“4 个方向”，分别调整全局、阴影、高光和中间调。

<p align="center">
  <a href="images/panels.png"><img src="images/panels.png" width="840" alt="暗房面板局部放大。左侧为 RGB 曲线和插值设置，右侧为 RGB 色彩平衡的分级控件"></a>
</p>
<p align="center">查看完整暗房　<a href="images/curves.jpg">RGB 曲线</a>　·　<a href="images/grading.jpg">RGB 色彩平衡</a></p>

### 快照对比

调整前点 **取快照**，调整后点 **对比**。用 **换布局** 在并排和分割视图之间切换。对照下图，可以看到提亮后草地和云层的层次变化。

<p align="center">
  <a href="images/snapshots.jpg"><img src="images/snapshots.jpg" width="100%" alt="同一张海岸照片，左侧为快照，右侧为提亮后的当前版本"></a>
</p>

<a name="keys"></a>

### 快捷键

- **调整照片**　<kbd>F6</kbd> 快速访问　<kbd>F7</kbd> RGB 曲线　<kbd>F8</kbd> 颜色均衡器　<kbd>F9</kbd> RGB 色彩平衡
- **查找模块**　<kbd>F10</kbd> 已启用模块　<kbd>F12</kbd> 搜索全部模块
- **切换示波器**　按住 <kbd>Shift</kbd>，依次用 <kbd>1</kbd> 直方图、<kbd>2</kbd> 波形、<kbd>3</kbd> RGB 分量、<kbd>4</kbd> 矢量、<kbd>5</kbd> 双图
- **比较版本**　<kbd>Shift</kbd> + <kbd>&#92;</kbd> 取快照　<kbd>&#92;</kbd> 对比最近快照　<kbd>Y</kbd> 换布局

<a name="restore"></a>

## 恢复原界面

**升级 darktable 前请先恢复。** 退出 darktable 及其命令行工具，在原解压目录双击 **Restore.cmd**。如果安装时指定了 `DARKTABLE_HOME`，恢复时也在相同设置下运行 `.\Restore.cmd`。

安装器将备份保存在 `%LOCALAPPDATA%\DT-Studio\backups`。恢复完成前请保留它。若安装后改过主题、脚本或同名布局，请先另存改动。备份含个人配置和本地数据库，请勿公开分享。

## 第三方组件与开源协议

感谢 [DT Pro Blue](https://darktable.info/en/system-ui-2/darktable-themes-overview/darktable-themes-overview-2/) 和 [darktable](https://www.darktable.org/) 社区。Studio Blue 2 沿用原主题的版权声明，调整了界面配色、间距、图标和暗房布局。

- **主题基础**　[DT Pro Blue 改版样式表](theme/Studio-Blue.css) · [GPL-3.0-or-later](COPYING.txt)，保留原作者 Aurélien Pierre 的版权声明
- **光台、暗房与照片显影**　[darktable 5.8.0](https://www.darktable.org/about/) · GPL-3.0-or-later。需另行安装
- **界面控件与主题加载**　[GTK 3](https://www.gtk.org/) · GNU LGPL，[GLib](https://docs.gtk.org/glib/) · LGPL-2.1-or-later，随 darktable 提供
- **快速调整、示波器与快照**　[Lua 5.4](https://www.lua.org/license.html) · MIT。面板脚本调用 darktable 自带的 Lua 接口
- **安装和恢复**　[CPython 3.12 或更新版本](https://docs.python.org/3/license.html) · PSF License 2 及历史许可。只使用标准库，无需安装额外的 Python 包
- **布局预设与备份**　Python 标准库的 `sqlite3` 模块调用 [SQLite](https://www.sqlite.org/copyright.html)，SQLite 核心为公有领域软件
- **截图与界面对照**　[RevelRAW](https://github.com/tellodaniel/revelraw-sample-raw-files) 收录的 Ricoh GR III 样片，raw.pixls.us #3115 · CC0-1.0

[主题许可全文](COPYING.txt) · [面板脚本](theme/studio.lua) · [安装与恢复脚本](tools/studio.py)

各项许可适用于对应组件。Studio Blue 2 是独立的界面改版，安装包中不含 darktable、Python 和 RAW 原件。
