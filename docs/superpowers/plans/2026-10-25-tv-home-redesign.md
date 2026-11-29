# 电视桌面重设计 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 在现有 `com.gathin.tvhome` 桌面上完成 A 版布局、鼠标拖动排序、右键显示管理及离线动态壁纸，并覆盖升级到海信电视。

**Architecture:** 在工作目录下建立独立的 upstream fork `tvhome-custom/`，保留原包名和本机签名。应用卡片沿用 `AppAdapter`、`Order` 与 `LibraryApps`，新增鼠标事件适配；背景新增仅在首页可见时运行的原生视频层。现有遥控器行为和私有数据格式保持兼容。

**Tech Stack:** Java 17、Android SDK 34、Gradle、AndroidX RecyclerView、Android 11 ARMv7、ADB。

**Spec:** `docs/superpowers/specs/2026-10-25-tv-home-redesign-design.md`

## Global Constraints

- 沿用包名 `com.gathin.tvhome`，签名为 `C:\Users\loru\.android\debug.keystore` 对应证书，不卸载现有桌面。
- 真机为海信 VIDAA_TV、Android 11、32 位 ARM，屏幕 1920×1080。
- 动态壁纸本地播放、无运行时 `INTERNET` 权限，作者 John Fowler、Wikimedia Commons、CC BY 2.0 的署名必须可见。
- 当前父仓库的已删除文件是现存状态；不得恢复或清理。个人桌面 fork 放在 `tvhome-custom/`，不向 upstream 提交视频或重设计。
- 应用可经遥控器或鼠标操作；“从首页移除”不能卸载应用，隐藏应用仍在“全部应用”。

## Review Focus

- 普通鼠标单击卡片仍启动应用，移动幅度未过阈值不得排序；Task 2 的阈值测试覆盖。
- 从首页移除后可在全部应用加回，固定区与滚动区都能操作；Task 3 的集合测试和真机测试覆盖。
- 拖到无效区域、按返回取消或目标应用在拖动中消失时，不写入排序；Task 2 的取消测试覆盖。
- 视频解码失败或首页进入后台时不留下黑屏、音频或解码器；Task 4 的生命周期测试和真机测试覆盖。
- 新布局不遮住顶部输入源/网络/设置，应用卡片与名称在 1080p 下可读；Task 1 和 Task 5 的截图检查覆盖。

---

### Task 1: 独立源码与新版首页布局

**Files:**
- Create: `tvhome-custom/`（从 `Gathin23/cleanyourtv` 克隆的独立 Git 仓库）
- Modify: `tvhome-custom/launcher/app/src/main/res/layout/activity_main.xml`
- Modify: `tvhome-custom/launcher/app/src/main/res/values/config.xml`
- Modify: `tvhome-custom/launcher/app/src/main/java/com/gathin/tvhome/MainActivity.java`
- Test: `tvhome-custom/launcher/app/src/test/java/com/gathin/tvhome/TileFitTest.java`

**Interfaces:** 保留 `AppAdapter` 的 `reload()`、`movableCount()`、`keyAt()` 和现有遥控器监听接口；底部常用应用继续使用同一 adapter 与 `Order` 存储。

- [ ] 克隆 upstream，检查其 `AGENTS.md`、当前版本、基线单元测试和 `assembleRelease`；在独立分支工作，并记录当前电视 APK 及证书指纹。
- [ ] 扩展 `TileFitTest`：在 5 列下验证 1920×1080 和 1280×720 的卡片宽高均达到设计下限且适配列宽；运行该测试确认先失败。顶部与卡片区是否相交由真机截图验证。
- [ ] 修改布局与尺寸计算：顶部时钟/按钮，中间风景空间，底部半透明大卡片区和应用库入口；保持现有应用顺序及遥控器焦点路径。
- [ ] 运行新增测试及完整 `testReleaseUnitTest`、`lintRelease`、`assembleRelease`；安装前先用截图预览确认尺寸。
- [ ] 提交布局更改。

### Task 2: 鼠标拖动排序

**Files:**
- Create: `tvhome-custom/launcher/app/src/main/java/com/gathin/tvhome/MouseReorder.java`
- Create: `tvhome-custom/launcher/app/src/test/java/com/gathin/tvhome/MouseReorderTest.java`
- Modify: `tvhome-custom/launcher/app/src/main/java/com/gathin/tvhome/AppAdapter.java`
- Modify: `tvhome-custom/launcher/app/src/main/java/com/gathin/tvhome/MainActivity.java`

**Interfaces:** `MouseReorder(float thresholdPx)` 管理 `pointerDown(String key,float x,float y)`、`boolean pointerMove(float x,float y)`、`Move drop(String targetKey)`、`void cancel()`；`Move` 含源键与目标键。它不持有 View 或写文件。`MainActivity` 通过现有 `adapter.move()` 和 `Order.save()` 保存排序。

- [ ] 写单元测试覆盖点击与拖动阈值、插入排序、无效目标/取消、原应用消失；运行确认因缺少 `MouseReorder` 而失败。
- [ ] 实现最小 `MouseReorder` 状态逻辑，运行测试转绿。
- [ ] 在卡片与 RecyclerView 接入鼠标按下、拖动预览、落点和自动滚动；拖动成功后复用现有排序保存逻辑，失败时恢复卡片外观。
- [ ] 在真机用 `adb input mouse` 和接入的真实鼠标检查跨卡片移动、重启保留顺序、普通单击启动；运行完整测试和构建。
- [ ] 提交鼠标排序更改。

### Task 3: 右键首页显示管理

**Files:**
- Create: `tvhome-custom/launcher/app/src/main/java/com/gathin/tvhome/MouseContext.java`
- Create: `tvhome-custom/launcher/app/src/test/java/com/gathin/tvhome/MouseContextTest.java`
- Modify: `tvhome-custom/launcher/app/src/main/java/com/gathin/tvhome/AppAdapter.java`
- Modify: `tvhome-custom/launcher/app/src/main/java/com/gathin/tvhome/AppLibraryDialog.java`
- Modify: `tvhome-custom/launcher/app/src/main/java/com/gathin/tvhome/MainActivity.java`
- Modify: `tvhome-custom/launcher/app/src/main/res/values/config.xml`

**Interfaces:** `MouseContext.isSecondary(int source,int action,int buttons)` 判定右键；首页调用已有 `onTileLongPress()` 菜单，应用库按 `LibraryApps.visible()` 与 `LibraryApps.save(context,pkg,onHome)` 显示“添加到首页/从首页移除”。

- [ ] 写测试覆盖右键与左键区分、已显示/已移除应用的菜单动作、移除后可恢复；运行确认失败。
- [ ] 实现事件判定和菜单接入；开启应用库与卡片菜单，让所有应用始终可由应用库访问。
- [ ] 运行测试；用真实鼠标验证首页和应用库右键菜单及焦点返回，运行完整测试与构建。
- [ ] 提交右键管理更改。

### Task 4: 离线动态壁纸

**Files:**
- Create: `tvhome-custom/launcher/app/src/main/java/com/gathin/tvhome/AmbientVideoPlayer.java`
- Create: `tvhome-custom/launcher/app/src/main/java/com/gathin/tvhome/VideoPlaybackPolicy.java`
- Create: `tvhome-custom/launcher/app/src/test/java/com/gathin/tvhome/VideoPlaybackPolicyTest.java`
- Modify: `tvhome-custom/launcher/app/src/main/java/com/gathin/tvhome/MainActivity.java`
- Modify: `tvhome-custom/launcher/app/src/main/java/com/gathin/tvhome/LauncherSettingsActivity.java`
- Modify: `tvhome-custom/launcher/app/src/main/res/values-zh-rCN/strings.xml`
- Create: `tvhome-custom/launcher/app/src/main/res/raw/star_timelapse.webm`
- Create: `tvhome-custom/launcher/WALLPAPER-CREDITS.md`

**Interfaces:** `AmbientVideoPlayer.start()/stop()/close()` 由 `MainActivity` 生命周期调用；`VideoPlaybackPolicy.shouldPlay(homeVisible,reducedMotion,userEnabled,decoderAvailable)` 决定播放或静态回退。设置持久化，不改变现有壁纸选择数据。

- [ ] 写播放策略测试：可见且启用才播放，后台/关闭动态/解码失败时回退；运行确认失败。
- [ ] 从 Wikimedia Commons 官方文件页取得视频并核对来源、大小和许可；将来源与署名写入 credits。
- [ ] 实现视频层、静音循环、开始/暂停/释放、黑屏回退和设置开关；保留前景文字的暗幕。
- [ ] 运行测试、lint 和构建；在真机观察循环、切到其他应用、回桌面、关闭动态效果及低内存行为。
- [ ] 提交动态壁纸更改。

### Task 5: 覆盖安装与真机验收

**Files:**
- Create: `tvhome-custom/BUILD-TV.md`
- Output: `tvhome-custom/launcher/app/build/outputs/apk/release/app-release.apk`

**Interfaces:** 产物保留 `com.gathin.tvhome`，用已核对的本机签名覆盖安装；如验收失败，用先前备份的 APK 覆盖恢复。

- [ ] 运行完整 `testReleaseUnitTest lintRelease assembleRelease`，检查退出码和失败数；核对 APK 包名、签名与电视现装 APK。
- [ ] 用 `adb install -r` 覆盖安装，确认 Home 仍指向该包、原应用顺序与现有设置可读取。
- [ ] 在电视逐项验证鼠标单击/拖动/右键、应用库恢复、遥控器四向/确认/返回、动态壁纸循环/静态回退，保存私有截图作布局检查。
- [ ] 若真机验证失败，修复并重测；如果无法修复，覆盖装回备份 APK，报告未完成项。
- [ ] 写明安装、回退、素材署名和使用方法，提交最终更改。

## Self-review

- 布局、鼠标排序、右键显示管理、视频生命周期、真机部署各有任务和验证步骤。
- 所有新纯逻辑类先写失败测试；Android 视图与设备集成由真机操作验证。
- 视频源码和 APK 仅属于个人 fork；父仓库的已删除文件保持不动。
