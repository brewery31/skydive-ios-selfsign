# Changelog

## v0.30.0 · 自签版 Build 78

基于上游提交 `10456012c84261a648005dc594c07bde4c5a5370`。本分支修改了签名目标、依赖补丁、应用界面和诊断、截图调度、构建脚本及对应测试。完整文件差异可通过 `git diff 1045601 HEAD` 查看。

- 支持个人开发团队签名，通过 Clash Mi 的 10.7.0.1 回环连接本机。
- 在 Xcode 26.6 上构建，真机控制仍需 iOS 27 对应的开发服务。
- 分开处理设备发现与服务准备，列出缺少的服务，提供可选的 USB 恢复工具。
- Release 开启 Swift 全模块优化，保留 PNG 验证和点击后新画面检查。新增本地采集分段计时。

## 0.1.0-alpha.2

- Optional `CellUseTunnel` SwiftPM product with an embedded packet-tunnel provider
  and host connection controller.
- App-extension template, signing entitlements and standalone iOS host example
  for developers bundling the connection inside their own apps.
- IPv4 route validation, packet checksum/payload tests and unsigned iOS
  app/extension build checks.

## 0.1.0-alpha.1

Initial developer preview, derived from Phone Probe build 20.

- Root `CellUse` Swift package: observation/action protocol, ordered runner,
  bounded input delivery, replay/freshness checks and redacted diagnostics.
- Separate `CellUseRuntime` Apple adapter with native session ownership checks,
  cancellation, screenshots and tap/swipe/US-ASCII input.
- Reference iOS app branded cell-use (build 21), including local VPN routing,
  pairing, ordinary/continued background work and scripted experiments.
- Pinned, checksum-verified DeviceHub/idevice transport patches and build scripts.
- Apache-2.0 original source, retained upstream notices, setup and integration docs.
