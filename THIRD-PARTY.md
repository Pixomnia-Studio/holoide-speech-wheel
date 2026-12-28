# What is inside the wheel

The scripts here are MIT licensed (`LICENSE`). The wheel they build holds only the parts below, each on its own licence. None of them asks for anything but its notice.

The build reads each text from the pinned sources (`licences.py`) and puts them into the wheel, as `LICENSE` and `LICENSE-THIRD-PARTY.txt` in its `dist-info/licenses`. Those are what counts for a wheel. `licenses/` here has copies to read.

| Part | From | Licence | Copy in `licenses/` |
|---|---|---|---|
| CTranslate2 4.9.1 | the sources | MIT | `ctranslate2.txt` |
| oneDNN 3.1.1 | the sources, linked in | Apache-2.0 | `onednn.txt` |
| Xbyak | oneDNN's `src/cpu/xbyak` | BSD-3-Clause | `onednn-parts.txt` |
| ITT API | oneDNN's `src/common/ittnotify` | BSD-3-Clause. Intel offers it under GPL-2.0 or BSD; oneDNN takes and lists it under BSD | `ittnotify.txt` |
| Boost's `hash_combine` | oneDNN's `src/common/primitive_hashing.hpp` | BSL-1.0 | `onednn-parts.txt` |
| cpu_features | CTranslate2's `third_party` | Apache-2.0, and BSD-2-Clause for `ndk_compat` | `cpu-features.txt` |
| spdlog 1.10.0, with fmt 8.1.1 | CTranslate2's `third_party` | MIT | `spdlog.txt` |
| avx_mathfun | CTranslate2's `third_party` | MIT and Zlib, as its top says | `avx-mathfun.txt` |
| avx512_mathfun, of SIMD_Utils | CTranslate2's `third_party` | BSD-2-Clause | `simd-utils.txt`, which the build uses, since the source has no text of its own |
| JSON for Modern C++ | CTranslate2's sources | MIT | `json.txt` |
| PyTorch, a few lines | CTranslate2's `src/cpu/vec_avx.h` ("Code adapted from" PyTorch 1.12.0) and `vec.h` ("Implementation ported from PyTorch") | BSD-3-Clause | `pytorch.txt`, PyTorch's own `LICENSE`, which the build uses, since the sources have no text of it |
| half | CTranslate2's sources | MIT | `half.txt` |
| pybind11 2.13.6 | PyPI, compiled into the Python module | BSD-3-Clause | `pybind11.txt` |

The rest of oneDNN's `THIRD-PARTY-PROGRAMS` (GoogleTest, CMake modules, Xbyak_aarch64, Intel Graphics Compute Runtime) isn't in a CPU build for 64-bit Windows. The wheel carries that list whole all the same.

CTranslate2's ruy, CUTLASS, Thrust, cxxopts and GoogleTest aren't fetched or built. Its `BS_thread_pool.hpp` is only compiled in a build without OpenMP.

**Not in the wheel:** Intel's OpenMP and oneMKL, anything of NVIDIA's, and Microsoft's Visual C++ runtime, `vcomp140.dll` among it. The compiler's own start-up code is linked in, as in every program it builds.
