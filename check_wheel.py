"""Checks the finished wheel: what is in it, what it loads, and its licence texts.

    python check_wheel.py WHEEL

It has CTranslate2's library and Python module and no other, loads only Windows, Python and Microsoft's
Visual C++ runtime, and holds nothing of Intel's OpenMP, oneMKL or NVIDIA's CUDA.
"""

import re
import struct
import sys
import zipfile

WINDOWS = re.compile(r"(kernel32|advapi32|user32|shell32|ole32|ntdll|dbghelp|api-ms-win-.+)\.dll")
# Never in the wheel: whoever installs it needs Microsoft's redistributable.
RUNTIME = {"msvcp140.dll", "vcruntime140.dll", "vcruntime140_1.dll", "vcomp140.dll"}
LIBRARY = "ctranslate2/ctranslate2.dll"
MODULE = re.compile(r"ctranslate2/_ext\.cp312-win_amd64\.pyd")
VENDORS = (b"libiomp5md", b"Math Kernel Library Version", b"cublas64", b"cudnn64", b"THRUST_")
NEWEST_TOOLS = (14, 44)


def loads(data):
    """The DLLs a 64-bit Windows library loads, at once or when first used, and its linker's version."""
    pe = struct.unpack_from("<I", data, 0x3C)[0]
    if data[:2] != b"MZ" or data[pe : pe + 4] != b"PE\0\0":
        raise ValueError("it is no Windows library")
    count, optional_size = struct.unpack_from("<H12xH", data, pe + 6)
    optional = pe + 24
    magic, major, minor = struct.unpack_from("<HBB", data, optional)
    if magic != 0x20B:
        raise ValueError("it isn't 64-bit")
    sections = [
        struct.unpack_from("<4I", data, optional + optional_size + 40 * one + 8)
        for one in range(count)
    ]

    def offset(address):
        for size, start, raw_size, raw in sections:
            if start <= address < start + max(size, raw_size):
                return address - start + raw
        raise ValueError(f"address {address:#x} is in no section")

    names = set()
    # Of the data directories 1 is the imports and 13 the delayed ones, each a list that ends with zeros.
    for directory, entry_size, name_at in ((1, 20, 12), (13, 32, 4)):
        address = struct.unpack_from("<I", data, optional + 112 + 8 * directory)[0]
        if not address:
            continue
        entry = offset(address)
        while name := struct.unpack_from("<I", data, entry + name_at)[0]:
            start = offset(name)
            names.add(data[start : data.index(b"\0", start)].decode("ascii").lower())
            entry += entry_size
    return names, (major, minor)


def problems(path):
    found = []
    with zipfile.ZipFile(path) as wheel:
        names = wheel.namelist()
        native = [one for one in names if one.lower().endswith((".dll", ".pyd", ".exe", ".lib"))]
        if LIBRARY not in native or not any(MODULE.fullmatch(one) for one in native):
            found.append(f"it lacks {LIBRARY} or its Python module")
        for name in native:
            if name != LIBRARY and not MODULE.fullmatch(name):
                found.append(f"{name} has no place in it")
                continue
            data = wheel.read(name)
            found += [f"{name} holds {one.decode()}" for one in VENDORS if one in data]
            loaded, tools = loads(data)
            own = {"ctranslate2.dll", "python312.dll"} if name != LIBRARY else set()
            for dll in sorted(loaded - RUNTIME - own):
                if not WINDOWS.fullmatch(dll):
                    found.append(f"{name} loads {dll}")
            if tools > NEWEST_TOOLS:
                found.append(f"{name} was linked by {tools[0]}.{tools[1]}, newer than 14.44")
            print(f"{name}: linked by {tools[0]}.{tools[1]}, loads {', '.join(sorted(loaded))}")
        for text in ("LICENSE", "LICENSE-THIRD-PARTY.txt"):
            if not any(one.endswith(f".dist-info/licenses/{text}") for one in names):
                found.append(f"it lacks {text}")
    return found


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: python check_wheel.py WHEEL")
    found = problems(sys.argv[1])
    if found:
        sys.exit("\n".join(["the wheel isn't as it should be:", *found]))
    print("the wheel is as it should be")


if __name__ == "__main__":
    main()
