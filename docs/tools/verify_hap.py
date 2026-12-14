# -*- coding: utf-8 -*-
"""检查打包产物 HAP 的结构是否完整（不依赖设备）。

用法： python docs/tools/verify_hap.py [hap 路径]
"""
import glob
import json
import os
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def main():
    hap = sys.argv[1] if len(sys.argv) > 1 else None
    if not hap:
        found = glob.glob(os.path.join(ROOT, "entry", "build", "default", "outputs", "default", "*.hap"))
        if not found:
            print("没有找到 HAP，先执行 hvigorw assembleHap")
            return 1
        hap = found[0]

    with zipfile.ZipFile(hap) as z:
        names = z.namelist()
        manifest = json.loads(z.read("module.json").decode("utf-8"))
        pages_profile = "resources/base/profile/main_pages.json"

        ok = True
        checks = [
            ("module.json 存在", "module.json" in names),
            ("ArkTS 字节码 ets/modules.abc 存在", "ets/modules.abc" in names),
            ("资源索引 resources.index 存在", "resources.index" in names),
            ("页面清单 main_pages.json 存在", pages_profile in names),
            ("入口 Ability 已注册", bool(manifest["module"].get("mainElement"))),
            ("bundleName 非空", bool(manifest["app"].get("bundleName"))),
        ]
        print("HAP:", os.path.basename(hap), "({:.2f} MB)".format(os.path.getsize(hap) / 1024 / 1024))
        print("bundleName:", manifest["app"]["bundleName"])
        print("versionName:", manifest["app"].get("versionName"),
              "| minAPI:", manifest["app"].get("minAPIVersion"),
              "| targetAPI:", manifest["app"].get("targetAPIVersion"))
        print("mainElement:", manifest["module"].get("mainElement"),
              "| abilities:", [a["name"] for a in manifest["module"].get("abilities", [])])
        print("-" * 46)
        for label, passed in checks:
            print(("  [PASS] " if passed else "  [FAIL] ") + label)
            ok = ok and passed
        print("-" * 46)
        print("结论：", "HAP 结构完整，可安装运行" if ok else "HAP 结构有问题")
        return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main())
