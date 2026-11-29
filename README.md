# OKWW 声骸实时评分

这是一个通过 OKWW（ok-script 机制）加载的《鸣潮》声骸实时评分功能。它复用 OKWW 的 OCR 图像识别能力，评分逻辑参考 [XutheringWavesUID（小维）](https://github.com/Loping151/XutheringWavesUID)。

> 当前版本为玩票性质的 BETA 版。请在了解相关风险后按需使用。项目不会修改 OKWW 宿主程序源码。

## 功能

在查看或调谐单个声骸时，工具会显示：

- 主词条及其分数贡献（红框区域）；
- 已解锁副词条及其分数贡献（白框区域）；
- 当前总分：主词条加已解锁副词条；
- 理论最高分：剩余副词条均出现最有效词条、且数值达到最高档位时的分数。

这些信息可以帮助你判断声骸是否值得继续开启副词条。

启用「自动匹配评分模板」后，插件也可以识别共鸣者声骸页上选中的头像，为从该页打开的已装配槽位选择模板。
单件声骸详情中的「角色名装配中」优先用于选择模板。

## 游戏语言

目前经过测试，支持游戏设置为**简体中文**或**繁体中文**时识别单个声骸的主词条、副词条及数值，并进行评分。繁体中文词条和“角色名裝配中”会在匹配前转换为评分模板使用的简体名称。其他游戏语言尚未测试。

当前脚本版本为 **0.3.14**，内置 68 套 XW-UID 角色/多模态评分模板。更新后请重启 OKWW，使新的脚本和模板列表加载生效。

## 安装

### 1. 安装 OKWW

本功能依赖 OKWW 的 OKScript 机制和 OCR 能力。请先从 [ok-wuthering-waves](https://github.com/ok-oldking/ok-wuthering-waves) 了解并安装 OKWW；使用前请阅读其说明并自行评估风险。

### 2. 安装声骸评分脚本

新版 OKWW（已验证 v3.7.18 / OK Script 3）支持以下两种插件安装方式。

#### 从 GitHub 添加（推荐）

1. 打开 OKWW 的“插件”页面，点击“从 GitHub 添加”；
2. 输入仓库地址：`https://github.com/IceHe/okww-xwuid-echo-score`；
3. 确认安装 `echo-score.zip`，按 OKWW 提示重启。

OKWW 会读取本仓库的 [GitHub Releases](https://github.com/IceHe/okww-xwuid-echo-score/releases)
附件，并记录来源以检查后续版本更新。输入仓库地址即可，无需输入 ZIP 下载地址。

#### 从 ZIP 添加

1. 下载 [最新插件 ZIP](https://github.com/IceHe/okww-xwuid-echo-score/releases/latest/download/echo-score.zip)；
2. 打开 OKWW 的“插件”页面，点击“从 ZIP 添加”，选择下载的 `echo-score.zip`，无需解压；
3. 确认安装，按 OKWW 提示重启。

也可以直接下载仓库中的 [echo-score.zip](https://github.com/IceHe/okww-xwuid-echo-score/raw/refs/heads/main/echo-score.zip)。
请使用名为 `echo-score.zip` 的插件包；GitHub 的“Code → Download ZIP”和 Release 自动生成的
“Source code (zip)”包含整个仓库，不符合 OKWW 的插件包结构。

ZIP 本地安装不会记录 GitHub 来源，后续可重新导入新版 ZIP，或通过“从 GitHub 添加”安装以启用更新检查。

#### 手动复制（兼容旧版）

本仓库仍提供可直接复制的 [`echo-score/`](echo-score/) 目录。安装步骤：

1. 解压 `echo-score.zip`，或直接使用仓库中的 `echo-score` 文件夹；
2. 将整个文件夹复制到 OKWW 安装目录下的：

   ```text
   data/apps/ok-ww/working/ok_import/echo-score
   ```

   例如：

   ```text
   D:\ok-ww\data\apps\ok-ww\working\ok_import\echo-score
   ```

3. 重启 OKWW。

以上任一方式安装后，在 OKWW 的截图/连接页面选择鸣潮窗口并开始捕获，然后到“声骸评分”
页面打开“启用声骸评分”（旧版为卡片右上角开关）。评分设置修改后即时生效，无需点击任务“开始”。

### 3. 选择评分模板

打开“自动匹配评分模板”后，工具会根据单个声骸查看界面的“角色名装配中”选择模板，并在调谐界面沿用上一次识别结果；也可以在可输入搜索的下拉框中手动选择模板。

## 构建与目录结构

### 0.3.13：适配 OK Script 3

修复 OKWW v3.7.18 / OK Script 3 中 `echo_score_settings.py` 导入 `QtSvgWidgets` 失败的问题。
新版设置页面适配宿主的精简 Qt 和插件入口，保留评分开关、自动匹配、模板搜索与原有配置；
无需安装额外 Qt 组件，兼容旧版 OK Script。

本地全套 122 项测试通过（旧环境跳过 1 项新版专用测试），另在实际安装版环境通过 22 项
插件加载、设置持久化及恢复回归。完整退出并重启 OKWW 后生效；游戏内显示尚待重启后验收。

源码位于 [`echo-score/`](echo-score/)，其中包含设置页面、后台识别任务、繁简文字规范化、评分逻辑和角色模板数据。`echo-score.zip` 是该目录的打包副本，包含顶层 `echo-score/` 文件夹。

分发仓库更新插件目录或 ZIP 后，GitHub Actions 会先逐文件校验 ZIP，再按 manifest 的版本
创建 `v<版本号>` Release 并上传 `echo-score.zip`，供 OKWW 的“从 GitHub 添加”读取。
同版本已有 Release 时只校验附件一致，不覆盖已发布产物；插件内容变化应先递增版本并重新同步。
仅修改安装说明不改变插件版本。

维护者可在本仓库运行 `python scripts/verify_plugin_package.py` 检查包结构、入口文件和 ZIP 内容；
本地存在 `.venv` 时应使用该环境的 Python。发布流程见
[release.yml](.github/workflows/release.yml)。

### 维护者更新 XW-UID 权重

更新脚本位于 [开发仓库的 slim 分支](https://github.com/IceHe/ok-wuthering-waves/tree/slim)。
在 `E:/ok-wuthering-waves` 运行：

```powershell
.\.venv\Scripts\python.exe scripts\update_xwuid_echo_templates.py --check
.\.venv\Scripts\python.exe scripts\update_xwuid_echo_templates.py --publish --commit-push
```

第一条只检查变化；第二条拉取新角色、所有模态及更新权重，测试后同步 D 盘安装目录和本仓库，
递增脚本版本、重新打包 ZIP，并提交推送两个仓库。无变化时跳过发布。
提交推送前两个仓库需无未提交改动。更多选项见开发仓库 README。

### 仓库职责与发布状态

本仓库的 `main` 分支用于分发；源码开发、更新脚本及测试维护在
`IceHe/ok-wuthering-waves` 的 `slim` 分支。开发仓库修改评分代码或模板后，必须同步本仓库的
`echo-score/`，重新生成内容一致的 `echo-score.zip`，并将两个仓库分别提交推送。

2026-10-05 的 **0.3.10** 产物与维护流程已在提交
[5fcec3f](https://github.com/IceHe/okww-xwuid-echo-score/commit/5fcec3f041b69bc4badca9e2a3234bc3744ae8e4)
推送到 GitHub `main`；该次发布包含 68 套模板，三个导入目录和 ZIP 已校验，主项目 61 项测试通过。
这是功能发布记录，后续文档提交不会改变评分包版本。

完整的更新脚本选项、目录关系及操作说明见
[声骸评分维护与分发](https://github.com/IceHe/ok-wuthering-waves/blob/slim/docs/echo-score-maintenance.md)。

### 0.3.11 捕获恢复修复

修复鸣潮反复关闭、启动后评分不再显示的问题：导入任务现在会正确启动独立重连监控，
并在捕获对象暂时消失或窗口切换时跳过失效画面，避免异常导致宿主禁用评分任务。
同时处理窗口句柄复用、重连冷却期间连续重启和捕获尚未产出首帧的情况；73 项自动化测试通过。

复制本次更新后，需完整退出并重新启动一次 OKWW 加载修复代码；之后可保持 OKWW 运行，
再测试多次关闭和启动鸣潮。更新仅涉及脚本，不修改 OKWW 宿主源码。

### 0.3.12 重启恢复链路修复

0.3.11 只处理捕获重连仍不完整：窗口最小化/退出过程可能让 OKWW 自动暂停执行器，
从而停止评分和重连监控；原生涂层也可能保留旧窗口所有权或缓存已失效的渲染窗口。

本版评分改为独立只读循环，首次开始捕获后不再依赖宿主自动化是否暂停，直接读取新帧。
窗口重建后会核对并重建涂层；共享 OCR 串行执行，异常自动重试。
不会自动恢复战斗、点击等任务。评分启停使用“声骸评分”的总开关。
回归验证包含真实 Windows 隐藏窗口进程三轮退出/重启和生成包评分链路测试，
全套 87 项测试通过，并用 D 盘实际安装版框架进行兼容性回归。
这些测试不等于已经通过真实鸣潮客户端验收。

覆盖文件后请完整退出并重启一次 OKWW 加载代码；之后保持 OKWW 运行，再连续开关鸣潮测试。
更新仅涉及导入脚本，不覆盖宿主框架文件。

## 致谢与许可

- 感谢 [老王同学 OK](https://github.com/ok-oldking/ok-wuthering-waves) 开发 OKWW 及其 OKScript 机制；OKWW 使用 GNU Affero General Public License v3（AGPL-3.0）。
- 感谢 [Loping151（小维）](https://github.com/Loping151/XutheringWavesUID) 开源 XW-UID；其项目使用 GNU General Public License v3（GPL-3.0）。本项目的评分逻辑参考该项目。
- 本项目代码按 GNU GPL v3 发布，详见 [`LICENSE`](LICENSE)。第三方项目及其代码仍分别受各自许可证约束。

问题反馈和改进建议欢迎通过仓库 Issue 提交。
