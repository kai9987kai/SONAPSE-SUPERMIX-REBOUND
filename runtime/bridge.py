"""Compile a private local adapter against the pinned external C library.
The release never includes upstream object code or weight bytes.
"""
import argparse
import ctypes as ct
import os
from pathlib import Path
import platform
import subprocess
import sysconfig
from bench.files import ROOT, save, sha, system
from bench.setup import check
from bench.history import fixtures, worlds
from bench.agent_run import run
from .check import command, C, EVENTS
from src.vendor import V1, PILOT
from parallax.native_build import library, Output

SOURCE = V1/"native"
FLAGS = ["-std=c99","-O2","-Wall","-Wextra","-Werror","-Wpedantic","-ffp-contract=off",
         "-I",SOURCE]
FILES = [SOURCE/"parallax.c",C/"adapter.c",C/"rebound.c"]


def compile_native(path):
    if os.name!="nt":
        command(["clang",*FLAGS,"-fPIC","-shared",*FILES,"-lm","-o","bridge.so"],path)
        return path/"bridge.so"
    native = "arm64" in sysconfig.get_platform()
    arch = "arm64" if native else "x64"
    target = "aarch64" if native else "x86_64"
    (path/"ucrt.def").write_text("LIBRARY ucrtbase.dll\nEXPORTS\nexpf\ntanhf\nmemcpy\nmemmove\nmemset\n")
    command(["llvm-lib","/def:ucrt.def","/machine:"+arch,"/out:ucrt.lib"],path)
    for f in FILES:
        command(["clang","--target="+target+"-pc-windows-msvc",*FLAGS,
                 "-ffreestanding","-fno-stack-protector","-DPX_FREESTANDING","-c",f,"-o",f.stem+".obj"],path)
    command(["lld-link","/dll","/noentry","/nodefaultlib","/timestamp:0","/out:bridge.dll",
             "parallax.obj","adapter.obj","rebound.obj","ucrt.lib"],path)
    return path/"bridge.dll"


def compile_web(path):
    exports = ["px_size","px_unpack","px_init","px_reset","rb_px_step_v1","__heap_base"]
    command(["clang","--target=wasm32",*FLAGS,"-ffreestanding","-DPX_FREESTANDING","-nostdlib",
             *FILES,"-Wl,--no-entry,--allow-undefined,--strip-all,--export-memory",
             *["-Wl,--export="+x for x in exports],"-o","private.wasm"],path)
    return path/"private.wasm"


def validate(path):
    check()
    path = path.resolve()
    path.mkdir(parents=True,exist_ok=True)
    dll = compile_native(path)
    lib,model = library(dll)
    p = ct.c_void_p
    lib.rb_px_step_v1.argtypes = [p,p,ct.c_char_p,p,p,p,ct.c_uint,ct.c_uint]
    lib.rb_px_step_v1.restype = ct.c_int
    sizes = [lib.px_size(i) for i in range(6)]
    if sizes[:4]!=[388,228,52,29024]:
        raise RuntimeError("unexpected standard ABI")
    episodes = ticks = changes = 0
    for g,d,r in fixtures():
        for arm in ("M0","C0","M1","C1","C2"):
            for h in ((4,) if arm.endswith("0") else (2,3,4,6)):
                row,frames,_ = run(worlds.Timeline(g,r),d,arm,h,trace=True)
                agent,work,out,guard = (ct.create_string_buffer(sizes[0]),ct.create_string_buffer(sizes[1]),
                                        Output(),ct.create_string_buffer(10))
                lib.px_init(agent,1 if arm.startswith("M") else 2)
                lib.px_reset(agent,bytes.fromhex(row["packet"]),4)
                episodes += 1
                for t,f in enumerate(frames):
                    ptr = None if arm.endswith("0") else guard
                    args = (model,bytes.fromhex(f["obs"]),work,ct.byref(out),ptr,h,int(arm in ("M1","C2")))
                    before = (agent.raw,guard.raw)
                    value = lib.rb_px_step_v1(agent,*args)
                    expected = f["action"]+(0 if ptr is None else 4*EVENTS.index(f["reason"]))
                    if (value!=expected or f["proposal"]!=out.action or f["shadow"]!=out.fallback or
                            f["calls"]!=out.calls or f["probe"]!=out.probe or f["active"]!=out.active or
                            f["state"]!=guard.raw.hex()):
                        raise ValueError(f"mismatch {g['id']} {arm} {t} {value} {expected}")
                    after = (agent.raw,guard.raw)
                    agent.raw,guard.raw = before
                    if lib.rb_px_step_v1(agent,*args)!=value or (agent.raw,guard.raw)!=after:
                        raise ValueError("snapshot restore mismatch")
                    changes += int(f["action"]!=f["proposal"])
                    ticks += 1
    wasm = compile_web(path)
    return dict(episodes=episodes,decisions=ticks,restored=ticks,changes=changes,
                process=system(),target=sysconfig.get_platform(),sizes=sizes,
                native=sha(dll),private_wasm=sha(wasm),
                external_source=sha(SOURCE/"parallax.c"),adapter=sha(C/"adapter.c"),
                expanded_equals_python=True,checkpoint=sha(PILOT/"ascent/core28_v1.pico"))


if __name__=="__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--build",type=Path,default=ROOT/".work/bridge")
    p.add_argument("--report",type=Path)
    a = p.parse_args()
    result = validate(a.build)
    print(result)
    if a.report:
        save(a.report,result)
