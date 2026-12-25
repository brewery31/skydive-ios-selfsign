# Skydive iOS 自签版 · Clash Mi

**v0.30.0 · Release 78**　基于 [JuanQuenga/skydive-ios 的 Build 76](https://github.com/JuanQuenga/skydive-ios/tree/10456012c84261a648005dc594c07bde4c5a5370) 修改。保留原项目署名与 Apache 2.0 许可。

这个版本可以用自己的 Apple 开发团队在 Xcode 中签名。手机控制通过 Clash Mi 的本地回环连接，不编译内置 VPN 扩展。已在 macOS 26.2、Xcode 26.6 和 iOS 27.3 的真机上构建和启动。

- [自签、安装与恢复开发服务](Docs/ClashMi-local.md) · [Clash Mi 最小覆写](ClashMi.yaml)
- [构建脚本](Scripts/build-clash-mi.sh) · [改动记录](CHANGELOG.md)
- 仓库只提供源码。个人签名、开发者证书、设备配对记录、订阅和开发镜像均由使用者在本地配置。
- **隐私提示**　开启实时会话会把屏幕和麦克风内容发送给 OpenAI。只验证连接时请选择 Settings → Test phone control。

<div align="center">
  <img src="Docs/Brand/skydive.webp" width="100%" alt="Skydive for iOS — Control your iPhone by voice">
  <br><br>
  <strong>iOS 27</strong> &nbsp; · &nbsp; Swift 6 &nbsp; · &nbsp; SwiftUI &nbsp; · &nbsp; Metal &nbsp; · &nbsp; WebRTC
  <br><br>
  <a href="#first-session">First session</a> &nbsp; · &nbsp;
  <a href="#build-for-iphone">Build for iPhone</a> &nbsp; · &nbsp;
  <a href="#privacy-and-control">Privacy</a> &nbsp; · &nbsp;
  <a href="#inside-the-app">Inside the app</a>
</div>

<br>

> **“Open Spotify and go to Your Library.”**<br>
> **“Keep the music playing and open Calculator.”**

Skydive lets you talk to your iPhone across apps. It shares the screen and microphone with OpenAI, then translates the assistant’s commands into taps, swipes, typing, and Home presses. Once you’ve installed and paired the app, you can unplug the Mac.

> [!NOTE]
> **Unofficial iOS client · v0.30.0 · Build 78 · Personal signing with Clash Mi**<br>
> This independent project has no affiliation with or endorsement from OpenAI or Apple. It requires a ChatGPT account with Skydive access. The connection is experimental, and service changes can break sign-in or live sessions.

## First session

| | On your iPhone |
|:--:|:--|
| **01** | **Connect ChatGPT.** Approve sign-in on OpenAI’s page. The app saves your session in the iPhone Keychain. |
| **02** | **Set up phone control.** Keep Wi-Fi on and your phone upright. Allow Local Network access and connect Clash Mi with the loopback override. If prompted, follow the pairing instructions below. |
| **03** | **Start session.** Confirm sharing and allow the microphone. Wait for **Listening**, then say *“Open Calculator and tap seven.”* |
| **04** | **Check the result.** Tap the Live Activity to return to Skydive. Choose **Pause** to take a break or **Stop session** to finish. |

<details>
<summary><strong>Pair this iPhone for the first time</strong></summary>

In **Settings → Phone control**, tap **Start pairing**. Wait for six digits to appear before leaving Skydive. Open the iPhone’s **Settings → Privacy & Security → Developer Mode**, select **Skydive**, and enter the code. Keep it private.

Return to Skydive and tap **Done** when the screen and touch checks finish. Future sessions reuse the saved pairing.

</details>

## Build for iPhone

This fork uses a personal development team and an external Clash Mi tunnel. See the [setup guide](Docs/ClashMi-local.md) for the tested toolchain and device preparation.

Copy `Config/Local.xcconfig.example` to `Config/Local.xcconfig`, set a unique bundle ID and your own team ID, then run the following from the repository root.

```sh
bash Scripts/build-clash-mi.sh
```

The Release app is written to `.build/DerivedData/Build/Products/Release-iphoneos/CellUseDemo.app`. Keep the same bundle ID and team to update an existing installation. Prepare the iOS 27 developer services separately. Connect Clash Mi with [this minimal override](ClashMi.yaml) before pairing. Skydive leaves your VPN settings alone.

## Opening apps

Try “Open Spotify”, “Open Clock” or “Open Apple Maps”. Skydive keeps one app-service connection per paired session and handles launches alongside screenshot capture. It doesn’t terminate running apps or pass arguments. If the app service is unavailable, Skydive can still use Home or Search. Check the destination since a successful request doesn’t guarantee the app came to the front.

Use **Settings → Open apps directly** to turn this feature on or off. **Usage & history** separates time waiting for a launch request to be picked up, time spent in the app service and time waiting for the next screen.

For a fixed alarm routine, create a shortcut called **Skydive Alarms** in Apple Shortcuts. Choose your usual alarms and set the action to **Turn On** so running it twice doesn’t turn them off. Test it, then enable **Settings → Use my alarm shortcut**. Say “Run my alarm shortcut” from the listening screen. Only enable this if you trust the shortcut, since it can run all its actions. Skydive sends no parameters and allows one attempt per session. Requests for specific time ranges still use visual control in Clock.

## Privacy and control

> [!IMPORTANT]
> **Start session** shares your microphone and entire screen, including visible notifications. After the first confirmation, sharing starts with one tap. Returning to the app keeps sharing active until you pause or stop.

- **Your controls** · Use **Settings → Ask before sharing next time** to restore the confirmation. Sign out in Settings to remove the saved ChatGPT session.
- **Your data** · The local report records timings, command categories and outcomes. It excludes screenshots, audio, transcripts, typed text and coordinates. Skydive keeps the latest 20 reports on this iPhone, including start dates and build numbers. Use **Settings → Usage & history → Delete history** to clear them.
- **Your usage** · **Settings → Usage & history** shows available account limits and estimates the change during a session. Rounding, delayed updates and other activity can affect the estimate.
- **Your safety** · A delivered tap can still hit the wrong target. Supervise actions, silence sensitive notifications and pause before opening private screens. Avoid purchases, passwords and destructive actions.

### Starting with the Action Button

On supported iPhones, open **Settings → Action Button → Shortcut → Choose a Shortcut** and select **Start Skydive**. Press and hold the button to launch the app. The shortcut requires local authentication and follows the same sign-in, setup and sharing preferences as the Start button. It leaves an active or paused session alone.

### Reading feedback and reviewing a run

The compact Dynamic Island shows five microphone bars while listening, and switches to a short preview when Skydive replies. The app checks the latest sound levels every 40 ms while backgrounded and skips redundant updates. The flower turns as Skydive performs actions or changes state. iOS controls how often the display refreshes. Press and hold to read the full preview. Skydive asks iOS to expand the Island only for answers, explicit spoken replies, and issues or questions for you—routine UI actions stay quiet. Progress updates stay quiet. iOS controls expansion and may play a sound. If screen updates or touch control stall, press and hold the Island for recovery instructions.

Choose **Settings → Hide reply previews** to keep reply text in Skydive. If Live Activities are unavailable, you can still read answers in the app.

Tap the **speech bubbles** at the top left to read, copy or share a reply. The latest 30 replies are stored in a protected file on this iPhone, excluded from backups and separate from run reports. Swipe to delete one, use the trash button to clear all, or sign out to erase history. Opening replies keeps the current session sharing. Pause first to keep past answers off the shared screen.

Open **Settings → Usage & history** and choose a run. The timeline shows when a command arrived for processing, how long it spent waiting in the queue, and how long the app waited for a new screen after delivery. The scroll categories describe finger travel as a fraction of the screen (8%, 25%, or 64%). Actual list movement depends on the app. The timeline keeps the latest 512 events per run. Help and reply events record their category only.

### Screen capture and microphone

Skydive streams a sequence of screenshots over WebRTC. It skips duplicate frames, waits for fresh images after taps and checks whether a list is still moving after a scroll. Fast animations can still make the next action take longer.

Use **Settings → Test microphone** to check sound locally without starting a session. **Test phone control** checks screenshot capture over the local VPN. Neither test sends audio or screenshots to OpenAI.

<details>
<summary><strong>Why we left out HEVC capture and Automation Mode</strong></summary>

- **HEVC display streaming.** During testing, both Skydive and Voice Memos received silence, even after Skydive closed. Restarting the iPhone restored sound. An [Apple engineer explains](https://developer.apple.com/forums/thread/837948) that interactive Device Hub sessions disable microphone and camera input for privacy. That makes the display service a likely cause. We couldn't confirm why the silence persisted or isolate the codec itself.
- **Automation Mode.** We tried reading the accessibility state of switches before tapping them. iOS sometimes requested a passcode on every session, startup could stall, and the automation indicator sometimes remained after Stop. This build uses screenshots to locate controls. Check important results, especially alarms.

</details>

## Inside the app

| Layer | What it does |
|---|---|
| [SwiftUI](Examples/CellUseDemo/GlideHome.swift) · [Metal](Examples/CellUseDemo/SkydiveGlass.swift) | Renders the glass mark and manages session controls. The animation respects Reduce Motion. |
| [WebRTC](Examples/CellUseDemo/GlideLive.swift) | Carries microphone audio, screen frames, commands and acknowledgments directly between the phone and Skydive. |
| [Frame processing](Examples/CellUseDemo/SkydiveRenderer.swift) | Resizes screen images off the main thread and skips identical frames when the screen is idle. |
| [Touch delivery](Examples/CellUseDemo/GlideCommands.swift) | Maintains contact through a drag and rejects queued input from an earlier screen after navigation. |
| [Live Activity](Examples/SkydiveActivity/SkydiveWidget.swift) | Shows sharing status on the Lock Screen and short replies in the expanded Dynamic Island. |
| [Local diagnostics](Examples/CellUseDemo/GlideDiagnostics.swift) | Records the last run and separates screen processing time from command execution. |

<details>
<summary><strong>Run the app checks on macOS</strong></summary>

```sh
set -e
for check in audio live reconnect login diagnostics renderer glass; do
  bash "Scripts/test-${check}.sh"
done
```

The glass test needs a Metal-capable Mac. These checks cover local behavior. Voice recognition, account access and accurate placement on the Home Screen still require a physical-device test.

</details>

## Future features

**Optional spoken replies** · Skydive could use Grok text-to-speech to read replies aloud while you’re using another app. Only the reply text would go to Grok. Skydive would keep handling microphone input and phone control, and you could still read each reply in your inbox.

## Credits

Built on [cell-use](https://github.com/Raynan00/cell-use/tree/61871a1df2ffe9850c13b599318b6c4e4292daee), [DeviceHub](https://github.com/JaviSoto/device-hub-ios), [idevice](https://github.com/jkcoxson/idevice) and [WebRTC](https://github.com/stasel/WebRTC). The live connection follows [Freefall’s protocol notes](https://github.com/colonelpanic8/freefall/blob/main/docs/protocol.md).

The Skydive artwork comes from the ChatGPT Mac app. This project is independent of OpenAI. See [LICENSE](LICENSE), [NOTICE](NOTICE) and [third-party notices](THIRD_PARTY_NOTICES.md) for attribution.
