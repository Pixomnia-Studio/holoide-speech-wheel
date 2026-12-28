"""Fetches the sources the wheel is built from into a new folder.

    python fetch_sources.py SOURCES

Each is fetched by its tag, and has to be the commit written here, so a tag that was moved stops the
build. CTranslate2 names the commits of its submodules itself; those the build uses are checked too.
"""

import subprocess
import sys
from pathlib import Path

SOURCES = {
    "CTranslate2": (
        "https://github.com/OpenNMT/CTranslate2.git",
        "v4.9.1",
        "88e735ac42a2a97c7c10daec4e7ce9db49edf562",
    ),
    "oneDNN": (
        # The project moved here from github.com/oneapi-src/oneDNN, which CTranslate2's script still
        # names and GitHub sends on. The tag is the same commit at both.
        "https://github.com/uxlfoundation/oneDNN.git",
        "v3.1.1",
        "64f6bcbcbab628e96f33a62c3e975f8535a7bde4",
    ),
}
SUBMODULES = {
    "third_party/cpu_features": "8a494eb1e158ec2050e5f699a504fbc9b896a43b",
    "third_party/spdlog": "76fb40d95455f249bd70824ecfcae7a8f0930fa3",
}


def git(folder, *arguments):
    done = subprocess.run(
        ["git", "-C", str(folder), *arguments], check=True, stdout=subprocess.PIPE, text=True
    )
    return done.stdout.strip()


def must_be(folder, commit):
    found = git(folder, "rev-parse", "HEAD")
    if found != commit:
        sys.exit(f"{folder} is at {found}, and the pinned commit is {commit}")
    print(f"{folder.name}: {commit}")


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: python fetch_sources.py SOURCES")
    top = Path(sys.argv[1]).resolve()
    if top.exists():
        sys.exit(f"{top} is there already: name a folder that isn't")
    for name, (url, tag, commit) in SOURCES.items():
        folder = top / name
        folder.mkdir(parents=True)
        git(folder, "init", "--quiet")
        git(folder, "fetch", "--quiet", "--depth", "1", url, f"refs/tags/{tag}")
        git(folder, "checkout", "--quiet", "--detach", "FETCH_HEAD")
        must_be(folder, commit)
    ctranslate2 = top / "CTranslate2"
    git(ctranslate2, "submodule", "--quiet", "update", "--init", "--depth", "1", *SUBMODULES)
    for path, commit in SUBMODULES.items():
        must_be(ctranslate2 / path, commit)


if __name__ == "__main__":
    main()
