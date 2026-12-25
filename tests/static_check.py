#!/usr/bin/env python3
"""Static smoke checks of src_CameraWithoutBlood.
usage: static_check.py <src_dir> <test_dir>
 - python syntax (ast) of the tools/*.py of src_ and of tools/df_validate.py of test_
 - .gitmodules: audio_engine is the shared engine src_AudioEngine at the same path; no other engine nested
 - no secret files / passwords in clear / absolute home paths in the versioned part of src_ (submodule checkouts under libs/ are skipped)"""
import ast, pathlib, re, sys

src = pathlib.Path(sys.argv[1]); tst = pathlib.Path(sys.argv[2])
bad = []

pys = sorted((src / "tools").glob("*.py")) + [tst / "tools" / "df_validate.py"]
for f in pys:
    try:
        ast.parse(f.read_text(), str(f)); print("ast ok", f.name)
    except Exception as e:
        bad.append(f"{f}: {e}")

gm = (src / ".gitmodules").read_text()
if not re.search(r'path = libs/firstparty/audio_engine\s+url = https://github.com/minervarr/src_AudioEngine\.git', gm):
    bad.append(".gitmodules: libs/firstparty/audio_engine must point to src_AudioEngine.git")
for forbidden in ("minervarr/audio_engine", "archive_engine", "vk_canvas", "Vk_Canvas_Lb_LAW"):
    if forbidden in gm:
        bad.append(f".gitmodules mentions {forbidden}")

skip_root = src / "libs"
for p in src.rglob("*"):
    if ".git" in p.relative_to(src).parts or not p.is_file():
        continue
    if skip_root in p.parents and "thirdparty" in p.parts and p.relative_to(src).parts[2] in ("flac","libebml","libmatroska","ncnn","rnnoise"):
        continue
    if skip_root in p.parents and p.relative_to(src).parts[1] == "firstparty":
        continue
    rel = p.relative_to(src)
    if {"build", ".gradle", ".cxx"} & set(rel.parts):   # build products of Gradle/CMake (git-ignored)
        continue
    if "libs" in rel.parts and p.suffix == ".so":
        continue
    if p.suffix in (".jks", ".keystore", ".pem", ".pk8") or p.name == "keystore.properties":
        bad.append(f"secret file in src_: {rel}"); continue
    if p.suffix in (".spv", ".bin", ".onnx", ".otf", ".pth", ".a", ".lib", ".so"):
        continue
    txt = p.read_text(errors="ignore")
    if "/home/" + "nerio" in txt:
        bad.append(f"absolute home path in {rel}")
    if re.search(r"(?<![\[\'\"])\b(storePassword|keyPassword)\s*[=:]?\s*['\"][^'\"]+['\"]", txt):
        bad.append(f"password in clear in {rel}")

if bad:
    print("FAIL:\n  " + "\n  ".join(bad)); sys.exit(1)
print("static_check OK")
