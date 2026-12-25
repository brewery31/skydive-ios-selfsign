# Skydive 自签版安装指南

该工程以 Xcode 26.6、iOS 26.5 SDK 编译，在 iOS 27.3 的手机上安装。应用仍依赖 iOS 27 的开发者服务。不要据部署目标推断它支持 iOS 26 的手机。

## 获取源码

```sh
git clone https://github.com/brewery31/skydive-ios-selfsign.git
cd skydive-ios-selfsign
```

## 在新 Mac 上自签

1. 安装并选择 Xcode，在 Settings → Accounts 登录自己的 Apple 账号，确认个人开发团队可用。连接 iPhone，信任 Mac，打开开发者模式。保持 Wi-Fi 开启。
2. 准备 Git、Python 3、XcodeGen、Rustup 和 iOS 的 ARM64 编译目标。下面的版本与本分支构建时一致。若已安装这些工具，可跳过对应命令。

```sh
brew install xcodegen rustup
export PATH="$(brew --prefix rustup)/bin:$PATH"
rustup toolchain install 1.95.0 --profile minimal
rustup target add aarch64-apple-ios --toolchain 1.95.0
cp -n Config/Local.xcconfig.example Config/Local.xcconfig
```

3. 在本地 `Config/Local.xcconfig` 填写自己唯一的 `PROBE_BUNDLE_ID` 和 `PROBE_TEAM`，不要提交这个文件。切勿拷贝他人的证书或配对文件。
4. 在项目根目录执行 `bash Scripts/build-clash-mi.sh`。如果 Xcode 要求确认 Swift 宏，请先核对来源，再在 Xcode 中允许项目所需的宏。默认构建 Release。上游的 `Scripts/build-macos.sh` 面向原版工程。
5. 在 Xcode 的 Devices and Simulators 窗口选择手机，将 `.build/DerivedData/Build/Products/Release-iphoneos/CellUseDemo.app` 添加到已安装应用。首次运行按需在 iPhone 的「设置 → 通用 → VPN 与设备管理」确认自己的开发者证书。只信任你认识的身份。
6. 用支持该手机的 Xcode 准备开发服务，或按下文使用可选的 USB 脚本。先准备好开发服务再测试控制。安装成功只说明签名和部署可用。
7. 在 Clash Mi 里新增名为 Skydive 的覆写，使用 [ClashMi.yaml](../ClashMi.yaml) 的内容。它只增加回环地址，使用者需自行配置正常可用的网络。选中覆写后连接。

首次配对时打开 Skydive → Settings → Phone control，允许本地网络。按提示到手机「设置 → 隐私与安全性 → 开发者模式」选择 Skydive，输入应用显示的配对码。配对码应仅在本机使用。

### 可选的 USB 恢复工具

仅在无法用当前 Xcode 准备兼容服务时使用。项目使用第三方 [pymobiledevice3](https://github.com/doronz88/pymobiledevice3)，镜像由它指定的第三方仓库提供，设备个性化签名需要连接苹果。先在项目根目录安装工具。

```sh
brew install uv
uv venv .build/mi-mobile --python 3.14
uv pip install --python .build/mi-mobile/bin/python pymobiledevice3==11.83.0
./恢复Skydive开发服务.command --check
```

## 使用

Clash Mi → 核心设置 → 覆写，选中 Skydive 并连接。覆写内容见项目根目录 ClashMi.yaml，只有 10.7.0.1 回环。恢复原配置时选回“内置-覆写”并重新连接。Skydive 不会代替用户切换 VPN。

在 Skydive 的 Phone control 重连。保持竖屏、解锁、Wi-Fi 开启、应用在前台。检查期间避免同时在 Mac 上启动 Xcode 设备操作。开发镜像检查在本机曾耗时 29 秒，期间设备发现、身份认证和隧道均已通过。该检查不包括屏幕和触控测试。

## 状态判断

测试用的 iOS 27.3 手机在使用 Xcode 26.6 镜像 17F113 时，开发者模式已开启，手机端和 USB 端都缺少键盘、触控、方向、截图四项服务。换用 27C47 后四项均可见，手机端 Phone control 已通过。新版会在发现服务缺失时直接列出缺项。

手机重启或旧版 Xcode 重新挂载镜像后，如果再次提示 Missing services，请退出 Xcode，用 USB 只接这台已解锁的手机，双击项目根目录的「恢复Skydive开发服务.command」。已有四项服务时不会替换。缺少服务时输入 y 才会临时替换镜像，这会中断调试。脚本仅在自身进程内取消代理环境变量，按需从 pymobiledevice3 指定的 GitHub 版本获取镜像并向苹果申请设备个性化签名。检查通过后回到 Skydive 重连。只检查可在项目目录执行 `./恢复Skydive开发服务.command --check`。

如果清理过 .build，需重新创建工具环境。

- Connecting to image service 表示正在连接镜像服务。
- Checking Developer Mode 表示正在查开发者模式。
- Checking personalized image 表示正在确认个性化开发镜像已挂载。
- Retry 1/1 表示开发镜像服务的临时通信错误触发了唯一一次重试。开发者模式关闭、无镜像或元数据不兼容直接报错。
- Opening input and orientation services 表示已通过开发镜像检查，正在连接输入和方向服务。
- Touch ready · Waiting for first screen 表示尚未收到第一帧。

## 构建和诊断

使用 Scripts/build-clash-mi.sh，保留 Config/Local.xcconfig 里的个人团队和应用标识。本地 Rust 工具链在 .build 内。Xcode 需要允许锁定版本的 DependenciesMacrosPlugin。安装时直接覆盖更新，勿先删除应用。个人描述文件到期后需要重新签名。

原生改动由 Scripts/mi-readiness.py 应用到临时构建副本。默认启动不会自动连接。调试时仅当显式传入 --mi-check 并设置 SKYDIVE_DDI_TEST=1 才会自动测试开发服务，且该模式会在打开输入和截图服务前返回。该进程需完全退出后再以普通模式运行。Library/Caches/mi-stages.txt 仅含阶段、时间和是否就绪，不含截图和配对信息。

## Release 78 性能

Scripts/build-clash-mi.sh 默认构建 Release。Swift 使用全模块优化，Rust 使用 release。Scripts/mi-capture.py 给已校验过的构建副本增加分段计时，沿用 PNG 及其原有尺寸和 CRC 校验。每次截图从开始计时，下一次最早在 100 毫秒后发起。单次采集超过这个间隔时直接进入下一轮。常规点击仍等两张新画面，仅跳过不可能用于下一步判断的首次渲染。右侧开关变化与滚动稳定性检查保持原样。

在 Settings → Usage & history → Performance 查看已结束的会话。Wait for first data 统计发出本地截图请求到取到首块 XPC 响应的时间，包含设备截图、编码和连接上的初始等待。Receive and unpack 包括后续接收与解析。Average frame processing 包括缩放和画面比较。Screen update after tap 统计点击完成到把新画面交给 WebRTC 的时间。以上均不能测出云端推理耗时或证明流量转发有问题。Screen frames per second 是共享期间交给 WebRTC 的平均帧率，受画面去重和节流影响。

只需检查手机连接时，Settings → Test phone control 会在首帧可用后断开，不会开启实时分享。实际操作延迟需要在用户主动开启的会话中测量。对比两次请尽量保持相同页面、操作和网络。不要用包含私人内容的画面做测试。
