"""Puts the licence texts of everything in the wheel into the folder it is packed from.

    python licences.py SOURCES PACKAGE

They are read from the pinned sources themselves, so they are those of what was compiled, but for
the two that the sources only name: SIMD_Utils and PyTorch, from licenses/. LICENSE is
CTranslate2's own and LICENSE-THIRD-PARTY.txt has the rest; setuptools takes both into the wheel's
dist-info/licenses. A text that isn't where it is expected stops the build.
"""

import importlib.metadata
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
# What oneDNN's own list has to name, or it isn't the list this was written for.
ONEDNN_NAMES = ("MITSUNARI Shigeo", "Intel Corporation", "Daniel James")
MIT_TERMS = "Permission is hereby granted, free of charge"


def read(path):
    if not path.is_file():
        sys.exit(f"no licence text at {path}")
    return path.read_text(encoding="utf-8", errors="replace").strip()


def head(path):
    """What a source file says before its first line of code."""
    lines = []
    for line in read(path).splitlines():
        if line.startswith("#"):
            break
        lines.append(line.rstrip())
    text = "\n".join(lines).strip()
    if "copyright" not in text.lower():
        sys.exit(f"the top of {path} has no copyright line")
    return text


def only(folders, name):
    found = sorted(one for folder in folders for one in folder.rglob(name))
    if len(found) != 1:
        places = " or ".join(str(folder) for folder in folders)
        sys.exit(f"{len(found)} files named {name} in {places}, and one was expected")
    return found[0]


def json_text(path):
    """JSON for Modern C++ names its makers in SPDX lines, each followed by its licence's name.

    Each maker is given with the licence the file names there. The terms added are the MIT License's,
    so another licence in the file stops the build until someone has looked at it.
    """
    source = read(path)
    if MIT_TERMS in source[:5000]:
        return head(path)
    makers, waiting = {}, []
    for line in source.splitlines():
        if "SPDX-FileCopyrightText:" in line:
            waiting.append(line.split("SPDX-FileCopyrightText:", 1)[1].strip())
        elif "SPDX-License-Identifier:" in line:
            licence = line.split("SPDX-License-Identifier:", 1)[1].strip()
            makers.update((maker, licence) for maker in waiting)
            waiting = []
    if not makers or waiting:
        sys.exit(f"{path} doesn't name each maker's licence in SPDX lines as expected")
    others = sorted(set(makers.values()) - {"MIT"})
    if others:
        sys.exit(f"{path} also names {', '.join(others)}, whose text isn't given here")
    own = read(HERE / "LICENSE")
    terms = own[own.index(MIT_TERMS) :]
    lines = [f"Copyright (c) {maker} (SPDX: {licence})" for maker, licence in makers.items()]
    return "\n".join([*lines, "", "The MIT License:", "", terms])


def pybind11_text():
    files = importlib.metadata.files("pybind11") or []
    found = [one for one in files if one.name == "LICENSE"]
    if not found:
        sys.exit("the installed pybind11 has no LICENSE")
    return read(Path(found[0].locate()))


def main():
    if len(sys.argv) != 3:
        sys.exit("usage: python licences.py SOURCES PACKAGE")
    ctranslate2, onednn = (Path(sys.argv[1]) / one for one in ("CTranslate2", "oneDNN"))
    package = Path(sys.argv[2])
    parts = ctranslate2 / "third_party"
    headers = (parts, ctranslate2 / "include")
    programs = read(onednn / "THIRD-PARTY-PROGRAMS")
    for name in ONEDNN_NAMES:
        if name not in programs:
            sys.exit(f"oneDNN's THIRD-PARTY-PROGRAMS doesn't name {name}")
    texts = [
        ("oneDNN", read(onednn / "LICENSE")),
        (
            "What oneDNN brings, by its THIRD-PARTY-PROGRAMS. Of these a CPU build for 64-bit "
            "Windows has Xbyak, the ITT API and Boost's hash",
            programs,
        ),
        (
            "ITT API, in oneDNN's src/common/ittnotify",
            read(onednn / "src/common/ittnotify/LICENSE.BSD"),
        ),
        ("cpu_features", read(parts / "cpu_features/LICENSE")),
        ("spdlog", read(parts / "spdlog/LICENSE")),
        ("fmt, in spdlog", head(parts / "spdlog/include/spdlog/fmt/bundled/format.h")),
        ("avx_mathfun", head(only(headers, "avx_mathfun.h"))),
        ("avx512_mathfun, of SIMD_Utils", read(HERE / "licenses/simd-utils.txt")),
        (
            "PyTorch, from which CTranslate2's src/cpu/vec.h and vec_avx.h adapt a few lines",
            read(HERE / "licenses/pytorch.txt"),
        ),
        ("JSON for Modern C++", json_text(only(headers, "json.hpp"))),
        ("half", head(only(headers, "half.hpp"))),
        ("pybind11", pybind11_text()),
    ]
    rule = "=" * 78
    whole = "What is compiled into this build of CTranslate2, each with its own licence.\n"
    for name, text in texts:
        whole += f"\n{rule}\n{name}\n{rule}\n\n{text}\n"
    write = {"LICENSE": read(ctranslate2 / "LICENSE") + "\n", "LICENSE-THIRD-PARTY.txt": whole}
    for name, text in write.items():
        (package / name).write_text(text, encoding="utf-8", newline="\n")
    print(f"{len(texts) + 1} licence texts are in {package}")


if __name__ == "__main__":
    main()
