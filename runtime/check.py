"""Run guard-only native parity first, then standalone wasm. No upstream ABI edits."""
import argparse
import ctypes as ct
from collections import Counter
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import time
from bench.files import ROOT, save, sha, system
from bench.agent_run import run
from bench.history import fixtures
from src.guard import advance, EMPTY, FRAME
from parallax.worlds import Timeline

HERE = ROOT/"runtime"
C = HERE/"c99"
EVENTS = ("wait","unknown","spent","left","mapper")


def vectors(path):
    counts = Counter()
    buf = bytearray()

    def emit(state,obs,a,b,h,alt):
        try:
            decision = advance(state,obs,a,b,h,bool(alt))
            code = EVENTS.index(decision.reason)*4+decision.action
            counts[decision.reason] += 1
            target = decision.state
        except ValueError:
            code,target = 255,state
            counts["invalid"] += 1
        buf.extend(state+obs+bytes((a,b,h,alt,code))+target)
        return target

    for g,d,r in fixtures():
        for arm in ("M1","C1","C2"):
            for h in (2,3,4,6):
                _,ticks,_ = run(Timeline(g,r),d,arm,h,trace=True)
                s = EMPTY
                for f in ticks:
                    s = emit(s,bytes.fromhex(f["obs"]),f["proposal"],f["shadow"],h,int(arm!="C1"))
                    if s.hex()!=f["state"]:
                        raise ValueError("trace mismatch")
                    counts["historical"] += 1
    rng = random.Random(771)
    for h in (2,3,4,6,60):
        for a in range(4):
            for b in range(4):
                state = EMPTY
                x = [rng.randrange(2) for _ in range(50)] + [0]*5
                for t in range(60):
                    x[50+a] = int(t>0)
                    state = emit(state,FRAME.pack(*x),a,b,h,0)
    for i in range(55):
        for v in (-1.,-0.,1.,.5,float("inf"),float("nan")):
            x = [0.]*55
            x[i] = v
            emit(EMPTY,FRAME.pack(*x),2,3,2,0)
    emit(EMPTY,FRAME.pack(*([0]*50+[1,1,0,0,0])),0,1,2,0)
    for a,b,h in ((4,1,2),(1,4,2),(1,2,0),(1,2,61)):
        emit(EMPTY,bytes(220),a,b,h,1)
    counts["records"] = len(buf)//245
    save(path,bytes(buf))
    return counts


def command(args,cwd,**kw):
    p = subprocess.run(list(map(str,args)),cwd=cwd,stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT,**kw)
    if p.returncode:
        raise RuntimeError(f"{args}: {p.returncode}\n{p.stdout.decode(errors='replace')}")
    return p.stdout.decode().strip()


WARN = ["-std=c99","-Wall","-Wextra","-Werror","-Wpedantic","-Wconversion","-Wshadow","-O2"]


def windows(out,path):
    report = {}
    (out/"kernel.def").write_text("LIBRARY KERNEL32.dll\nEXPORTS\nExitProcess\nReadFile\nGetStdHandle\n")
    host = system()["host_arch"].lower()
    targets = ["x86_64"] + (["aarch64"] if host in ("arm64","aarch64") else [])
    for arch in targets:
        abi = "arm64" if arch=="aarch64" else "x64"
        command(["llvm-lib","/def:kernel.def","/machine:"+abi,"/out:kernel.lib"],out)
        for san in [False,True]:
            label = abi + ("-ubsan" if san else "")
            opts = ["clang","--target="+arch+"-pc-windows-msvc",*WARN,"-ffreestanding","-fno-stack-protector",
                    "-nostdlib","-fstack-usage","-c"]
            if san:
                opts += ["-fsanitize=undefined,bounds","-fsanitize-trap=all"]
            for f in ("vectors","rebound"):
                command([*opts,C/(f+".c"),"-o",f+".obj"],out)
            command(["lld-link","/entry:start","/subsystem:console","/nodefaultlib","/out:"+label+".exe",
                     "vectors.obj","rebound.obj","kernel.lib"],out)
            with path.open("rb") as inp:
                command([out/(label+".exe")],out,stdin=inp)
            stack = (out/"rebound.su").read_text().splitlines()
            report[label] = dict(executed=True,ubsan_trap=san,emulated=arch=="x86_64" and host in ("arm64","aarch64"),
               object_size=command(["llvm-size","-A","rebound.obj"],out),
               static_frames=[x.rsplit(":",1)[-1] for x in stack],binary=sha(out/(label+".exe")))
        if arch=="x86_64":
            command(["clang","--target=x86_64-pc-windows-msvc",*WARN,"-ffreestanding","-nostdlib","-c",
                     C/"rebound.c","-o","sized.obj"],out)
            command(["lld-link","/dll","/noentry","/nodefaultlib","/out:rb.dll","/export:rb_step_v1",
                     "/export:rb_reset_v1","/export:rb_restore_v1","sized.obj"],out)
    return report


def posix(out,path):
    result = {}
    for tag,opts in (("native",[]),("sanitized",["-fsanitize=address,undefined","-fno-sanitize-recover=all"])):
        command(["clang",*WARN,*opts,C/"rebound.c",C/"vectors.c","-o",tag],out)
        with path.open("rb") as inp:
            command([out/tag],out,stdin=inp)
        result[tag] = dict(executed=True,binary=sha(out/tag))
    return result


def check(out,wasm=True):
    out = out.resolve()
    out.mkdir(exist_ok=True,parents=True)
    path = out/"vectors.bin"
    counts = vectors(path)
    result = dict(vectors=counts,sha256=sha(path),source=sha(C/"rebound.c"),
                  header=sha(C/"rebound.h"),compiler=command(["clang","--version"],out).splitlines()[0],
                  flags=WARN,state_bytes=10)
    result["native"] = (windows if os.name=="nt" else posix)(out,path)
    if wasm:
        command(["clang","--target=wasm32",*WARN,"-nostdlib","-ffreestanding",C/"rebound.c",
                 "-Wl,--no-entry,--export=rb_step_v1,--export=rb_restore_v1,--export=rb_reset_v1",
                 "-Wl,--export=__heap_base,--export-memory,--strip-all","-o","guard.wasm"],out)
        data = json.loads(command(["node",HERE/"wasm_check.cjs","guard.wasm",path],out))
        result["wasm"] = dict(**data,bytes=(out/"guard.wasm").stat().st_size,sha256=sha(out/"guard.wasm"))
    result["system"] = system()
    return result


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--build",type=Path,default=ROOT/".work/native")
    parser.add_argument("--native-only",action="store_true")
    parser.add_argument("--report",type=Path)
    args = parser.parse_args()
    result = check(args.build,not args.native_only)
    if args.report:
        save(args.report,result)
    print(json.dumps(result,indent=2))
