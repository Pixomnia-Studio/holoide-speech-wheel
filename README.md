# CTranslate2 for Windows, with oneDNN

A build of [CTranslate2](https://github.com/OpenNMT/CTranslate2) as a Python wheel for CPython 3.12 on 64-bit Windows, for the CPU only. It has the name, version and API of the wheel on PyPI, and differs in what is compiled in:

| | PyPI's wheel | This one |
|---|---|---|
| Matrix library | Intel oneMKL and oneDNN | oneDNN |
| OpenMP | Intel's, `libiomp5md.dll` | Microsoft's, `vcomp140.dll`, which isn't in the wheel |
| CUDA | Yes | No |

So everything in it is under a permissive licence: [THIRD-PARTY.md](THIRD-PARTY.md). This is no release of the CTranslate2 or oneDNN projects, and they don't support it.

## Using it

Take the wheel from the [release page](https://github.com/Pixomnia-Studio/holoide-speech-wheel/releases) and check its SHA-256 against `SHA256SUMS`. Each release also has GitHub's signed statement that this repository's workflow built it, which GitHub's command line checks:

    gh attestation verify <the wheel> --repo Pixomnia-Studio/holoide-speech-wheel

It needs Microsoft's **Visual C++ Redistributable for Visual Studio 2015-2022 (x64)**, 14.44 or newer, which brings `msvcp140.dll`, `vcruntime140.dll`, `vcruntime140_1.dll` and `vcomp140.dll`. These are never in the wheel.

The wheel's name has a build tag, as in `ctranslate2-4.9.1-1onednn-cp312-cp312-win_amd64.whl`, which tells it from PyPI's. The version inside is CTranslate2's own.

## What it is built from

| | Version | Commit or hash |
|---|---|---|
| CTranslate2 | `v4.9.1` | `88e735ac42a2a97c7c10daec4e7ce9db49edf562` |
| oneDNN | `v3.1.1` | `64f6bcbcbab628e96f33a62c3e975f8535a7bde4` |
| cpu_features and spdlog | CTranslate2's submodules | in `fetch_sources.py` |
| pybind11, setuptools, wheel, packaging | in `requirements.txt` | their SHA-256 there |
| CPython | 3.12.10 | the version only: `setup-python` fetches it |
| Compiler | Visual Studio 2022, toolset 14.44 | the runner's own |

No source is patched. The flags are in `build.cmd`:

- **oneDNN** with those of CTranslate2's own Windows build: a static library, for inference, with convolution and reorder only.
- **CTranslate2** with `WITH_DNNL=ON`, `WITH_MKL=OFF`, `WITH_CUDA=OFF` and `OPENMP_RUNTIME=COMP`, the compiler's own OpenMP.

`check_wheel.py` then refuses a wheel with another library in it, one that loads anything but Windows, Python and Microsoft's runtime, one that holds names of Intel's OpenMP, oneMKL or CUDA, and one without its licence texts.

## Releasing

Push a tag that starts with `v` and a digit. By habit it is CTranslate2's version and the build's number:

    git tag v4.9.1-1
    git push origin v4.9.1-1

The workflow builds, checks and loads the wheel, prints its SHA-256, signs the attestation, and makes the release with the wheel and `SHA256SUMS`. A push to `main`, a pull request or a run by hand builds the same and releases nothing; its wheel is the run's artifact. Don't replace a file of a release: whoever pinned its hash would be refused. Raise `BUILD_TAG` in `build.cmd` and make a new tag.

For another version of CTranslate2: change its tag and commit in `fetch_sources.py`, look at which oneDNN its `python/tools/prepare_build_environment_windows.sh` names, look again at what its `third_party` folder brings, and update the tables here and in `THIRD-PARTY.md`.

## Building it by hand

With Visual Studio 2022, Git and CPython 3.12 for 64-bit Windows, in a new virtual environment:

    python -m pip install --require-hashes --only-binary :all: --no-deps -r requirements.txt
    python fetch_sources.py sources
    build.cmd sources work .venv\Scripts\python.exe
    python check_wheel.py work\wheel\<the wheel>

`ctranslate2.dll` names the folder it was built in, so choose one whose name may be read by everyone.

## To do

Looked up on 2026-12-28, by `git ls-remote --tags` and PyPI's own list of files:

- [x] **The actions' commits** in `.github/workflows/build.yml`, each beside the exact version tag its comment names. `attest-build-provenance` too, whose step is on now.
- [x] **The sources' commits** in `fetch_sources.py`: CTranslate2 `v4.9.1`, oneDNN `v3.1.1` at its new address and its old one, and `cpu_features` (`v0.7.0`) and `spdlog` (`v1.10.0`) as CTranslate2's `third_party` folder has them at `v4.9.1`.
- [x] **The hashes** in `requirements.txt` and `requirements-test.txt`: each is that version's wheel on PyPI, for CPython 3.12 on 64-bit Windows where it matters.
- [x] **The licence texts.** `fetch_sources.py` and `licences.py` ran on the pinned sources and found every text where they look for it. The copies in `licenses/` agree with them.

To take an action's newer version, find its commit in `git ls-remote --tags https://github.com/actions/<name>`, beside an exact version tag. An annotated tag has a second line that ends with `^{}`, and the commit is on that one. A page of the commit that opens on GitHub proves nothing, since commits of anybody's fork open there too.

Before the first release:

- [ ] **What was never run.** The wheel was built once by hand with an earlier script, on toolset 14.50 of a newer Visual Studio. These differ from it, and the first run has to prove them:
  - Visual Studio 2022 only, by `vswhere`'s version range, with `-vcvars_ver=14.44`, and the CMake and Ninja that come with it. GitHub's list for `windows-2022` has Visual Studio 17.14 with its C++ tools and CMake, but nothing was built there.
  - The build tag in the wheel's name, `--build-number 1onednn`. It was tried on an empty package only.
  - `check_wheel.py` on a good wheel. It does refuse PyPI's.
  - The whole workflow, the release and its attestation among it: only a tag runs those two.
  - As many jobs at once as the PC has processors, unless `JOBS` is set. It was 8.
- [ ] **The first wheel's own texts.** Read `LICENSE-THIRD-PARTY.txt` in it once.
