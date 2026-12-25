#!/usr/bin/env python3
"""Gate for cwb_native_arm64_build: SKIP (exit 77) if libonnxruntime.so is missing, else run native_build.cmake.
Usage: native_build_gate.py <SRC_DIR> <cmake-exe> [cmake args ...]   (args are passed as-is to `cmake`)"""
import os
import subprocess
import sys

src, cmake, *args = sys.argv[1:]
so = os.path.join(src, "libs", "thirdparty", "onnxruntime", "lib", "arm64-v8a", "libonnxruntime.so")
if not os.path.isfile(so):
    print("SKIP: falta libonnxruntime.so: descargalo/compilalo y ponlo en "
          "libs/thirdparty/onnxruntime/lib/<abi>/ (esperado: %s)" % so)
    sys.exit(77)
sys.exit(subprocess.call([cmake] + args))
