"""Check Skydive services over USB without opening any screen or input session."""
import argparse
import hashlib
import json
import plistlib
from pathlib import Path
import subprocess
import sys
import time

CLI = Path(sys.executable).with_name("pymobiledevice3")
SERVICES = {
    "hid.universalhidservice": "键盘",
    "hid.indigo": "触控",
    "devicecontrol": "方向",
    "screencaptureservice": "截图",
}


def query(*args):
    return json.loads(subprocess.check_output([CLI, *args], timeout=30))


def check(device):
    info = query("remote", "rsd-info", "--userspace", "--udid", device)
    props = info["Properties"]
    if not (props["ProductType"].startswith("iPhone") and props["OSVersion"].split(".")[0] == "27"):
        raise SystemExit("此脚本仅供 iOS 27 的 iPhone 使用。")
    missing = [label for key, label in SERVICES.items()
               if "com.apple.coredevice." + key not in info["Services"]]
    if missing:
        print("尚未提供的服务有" + "、".join(missing) + "。")
        return False
    print("键盘、触控、方向、截图服务均已提供。保持 Clash Mi 连接，在 Skydive 中点 Reconnect 即可。")
    return True


def verify_image():
    from pymobiledevice3.services.cryptexd import (
        CRYPTEX1_PAYLOAD_KEYS, LATEST_DDI_BUILD_ID, _cryptex_build_identity, fetch_cryptex_ddi,
    )
    base = fetch_cryptex_ddi()
    manifest = plistlib.loads((base / "BuildManifest.plist").read_bytes())
    if manifest["ProductBuildVersion"] != LATEST_DDI_BUILD_ID:
        raise SystemExit("镜像版本不匹配，已停止。")
    entries = _cryptex_build_identity(manifest, base)["Manifest"]
    for name in CRYPTEX1_PAYLOAD_KEYS:
        item = entries[name]
        path = (base / item["Info"]["Path"]).resolve()
        if not path.is_relative_to(base.resolve()) or hashlib.sha384(path.read_bytes()).digest() != item["Digest"]:
            raise SystemExit("镜像文件校验失败，已停止。")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="只检查，不替换镜像")
    args = parser.parse_args()
    devices = query("usbmux", "list", "--usb", "--simple")
    if len(devices) != 1:
        raise SystemExit("请只用 USB 连接一台已信任本机的 iPhone，解锁后再试。")
    device = devices[0]
    if check(device):
        return
    if args.check:
        raise SystemExit(1)
    print("请先退出 Xcode 并结束调试。替换临时开发镜像会中断调试，需联网向苹果申请设备签名。")
    if input("为当前 USB 连接的 iPhone 恢复开发服务？输入 y 确认，直接回车取消。").strip().lower() != "y":
        return
    verify_image()
    subprocess.run([CLI, "mounter", "auto-mount", "--userspace", "--udid", device, "--replace"], check=True)
    for delay in (3, 5, 8):
        time.sleep(delay)
        if check(device):
            return
    raise SystemExit("服务仍未就绪，请退出 Xcode 并检查手机是否解锁。")


if __name__ == "__main__":
    try:
        main()
    except (subprocess.SubprocessError, OSError, ValueError, KeyError):
        raise SystemExit("检查或恢复未完成，请确认手机已解锁、USB 连接正常且 Mac 可以联网。")
