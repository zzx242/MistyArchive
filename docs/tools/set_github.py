# -*- coding: utf-8 -*-
"""把 GitHub 账号 / 仓库链接写进 README 与报告（表 1.1），并重新生成报告。

用法：
    python docs/tools/set_github.py <用户名> [仓库名]

例：
    python docs/tools/set_github.py zzx  MistyArchive
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def main():
    if len(sys.argv) < 2:
        print("用法: python docs/tools/set_github.py <用户名> [仓库名]")
        return 2
    user = sys.argv[1].strip()
    repo = sys.argv[2].strip() if len(sys.argv) > 2 else "MistyArchive"
    url = "https://github.com/{}/{}".format(user, repo)

    readme = os.path.join(ROOT, "README.md")
    with open(readme, encoding="utf-8") as f:
        text = f.read()
    text = text.replace("- GitHub：待填写", "- GitHub：{}".format(url))
    text = text.replace("- GitHub：https://github.com/待填写", "- GitHub：{}".format(url))
    with open(readme, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)

    import json
    cfg_path = os.path.join(ROOT, "docs", "github.json")
    with open(cfg_path, "w", encoding="utf-8") as f:
        json.dump({"user": user, "repo": repo, "repo_url": url}, f, ensure_ascii=False, indent=2)

    env = dict(os.environ)
    env["GITHUB_USER"] = user
    env["GITHUB_REPO_URL"] = url
    print("重新生成报告…")
    subprocess.check_call([sys.executable, os.path.join(ROOT, "docs", "tools", "build_report.py")], env=env)

    print("已写入：{}".format(url))
    print("接下来在仓库根目录执行：")
    print("  git remote add origin {}.git".format(url))
    print("  git push -u origin main")
    print("然后把同一个链接填进学习通作业答案。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
