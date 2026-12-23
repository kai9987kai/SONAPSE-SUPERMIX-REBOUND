"""Verify the integrated receiver on fresh traces of all locked Python decisions.

Consumes local-only streams from runtime.stream. Reuses validated batches after
an AC interruption. No policy code changes and no exported upstream weights.
"""
import argparse
import ctypes as ct
import gzip
import json
import os
from pathlib import Path
import platform
import struct
import subprocess
import sysconfig
import tempfile
import time

from bench.files import ROOT, sha, canonical, digest, read, save, system, on_power
from bench.freeze import verify
from bench.shards import LOCKED
from .bridge import C, FLAGS, FILES, PILOT, command
from .stream import CACHE, SIZE

HERE = ROOT/"runtime"
BATCH = 16


def native_machine():
    if os.name!="nt":
        return {"os":platform.machine(),"process":platform.machine()}
    wow = ct.c_ushort()
    native = ct.c_ushort()
    if not ct.windll.kernel32.IsWow64Process2(ct.c_void_p(-1),ct.byref(wow),ct.byref(native)):
        raise OSError("IsWow64Process2 failed")
    names = {0xaa64:"arm64",0x8664:"x64",0x14c:"x86"}
    # Windows may return UNKNOWN in the WOW field for x64 on ARM64.
    # Use the interpreter target for Python and the native field for the OS.
    return dict(os=names[native.value],python_target=sysconfig.get_platform(),
                wow_machine=names.get(wow.value,"unspecified"))


def compile_targets(out, machine):
    build = [*FILES,C/"conformance.c"]
    targets = {}
    if os.name!="nt":
        for name,flags in [("native",[]),("sanitized",["-fsanitize=address,undefined","-fno-sanitize-recover=all"])]:
            command(["clang",*FLAGS,*flags,*build,"-lm","-o",name],out)
            targets[name] = ([out/name],dict(emulated=False,sanitized=bool(flags)))
        return targets
    (out/"kernel.def").write_text("LIBRARY KERNEL32.dll\nEXPORTS\nExitProcess\nReadFile\nGetStdHandle\n")
    (out/"ucrt.def").write_text("LIBRARY ucrtbase.dll\nEXPORTS\nexpf\ntanhf\nmemcpy\nmemmove\nmemset\nmemcmp\n")
    for arch in (["arm64","x64"] if machine["os"]=="arm64" else ["x64"]):
        triplet = "aarch64" if arch=="arm64" else "x86_64"
        for dll in ("kernel","ucrt"):
            command(["llvm-lib","/def:"+dll+".def","/machine:"+arch,"/out:"+dll+".lib"],out)
        flags = ["--target="+triplet+"-pc-windows-msvc", *FLAGS,
                 "-DPX_FREESTANDING","-ffreestanding","-fno-stack-protector","-nostdlib","-c"]
        for sanitized in (False,True):
            label = arch+("-ubsan" if sanitized else "")
            opts = ["-fsanitize=undefined,bounds","-fsanitize-trap=all"] if sanitized else []
            for source in build:
                command(["clang",*flags,*opts,source,"-o",source.stem+".obj"],out)
            command(["lld-link","/entry:start","/subsystem:console","/nodefaultlib","/timestamp:0",
                     "/out:"+label+".exe",*[s.stem+".obj" for s in build],"kernel.lib","ucrt.lib"],out)
            targets[label] = ([out/(label+".exe")],dict(emulated=arch!=machine["os"],sanitized=sanitized))
    return targets


def inputs(folder, panel, limit):
    base = folder/panel
    root = ROOT/"reports/runs"/panel
    cfg = read(root/"plan.json")
    seal = sha(root/"seal.json")
    if limit:
        parts = [read(base/f"{i:05d}.json") for i in range(limit)]
    else:
        inventory = read(base/"inventory.json")
        parts = inventory["parts"]
        if inventory["seal"]!=seal or len(parts)!=cfg["shards"]:
            raise ValueError("incomplete inventory")
    src = sha(HERE/"stream.py")
    for i,part in enumerate(parts):
        if part["key"]!=digest(canonical([src,seal,i])):
            raise ValueError("different stream source")
    for start in range(0,len(parts),BATCH):
        rows = parts[start:start+BATCH]
        payload = bytearray()
        episodes = frames = changed = 0
        for j,r in enumerate(rows,start):
            path = base/f"{j:05d}.gz"
            data = gzip.decompress(path.read_bytes())
            if (r["packed"]!=sha(path) or digest(data)!=r["logical"] or
                    len(data)!=8*r["episodes"]+SIZE*r["frames"]):
                raise ValueError("stream corruption")
            payload.extend(data)
            episodes += r["episodes"]
            frames += r["frames"]
            changed += r["interventions"]
        yield start, episodes, frames, changed, payload


def execute(name, args, path, cwd, episodes, ticks):
    start = time.perf_counter()
    if name=="wasm":
        info = json.loads(command([*args,path],cwd))
        if info["ticks"]!=ticks or info["episodes"]!=episodes:
            raise ValueError("wasm count mismatch")
    else:
        with path.open("rb") as stream:
            child = subprocess.run([str(x) for x in args],stdin=stream,cwd=cwd,check=False)
        if child.returncode:
            code = child.returncode-100
            raise RuntimeError(f"{name} returned {child.returncode} (if frame mismatch, "
                               f"episode {code//600} tick {code//10%60} field {code%10})")
    return time.perf_counter()-start


def check(folder, limit):
    lock = verify()
    if not on_power():
        raise RuntimeError("AC required")
    build = folder/"build"
    build.mkdir(parents=True,exist_ok=True)
    machine = native_machine()
    targets = compile_targets(build,machine)
    reference = read(ROOT/"reports/bridge.json")
    wasm = ROOT/".work/bridge/private.wasm"
    pico = PILOT/"ascent/core28_v1.pico"
    if sha(wasm)!=reference["private_wasm"] or sha(pico)!=reference["checkpoint"]:
        raise ValueError("different private runtime")
    targets["wasm"] = (["node",HERE/"conform.cjs",wasm],
                       dict(node=command(["node","-v"],build),arch=command(["node","-p","process.arch"],build)))
    binaries = {k:dict(**info,sha256=sha(argv[-1])) for k,(argv,info) in targets.items()}
    sources = {f.name:sha(f) for f in (C/"conformance.c",HERE/"stream.py",
                                        HERE/"conform.cjs",Path(__file__),*FILES)}
    result = dict(complete=not limit,machine=machine,binaries=binaries,sources=sources,panels={},
                  compiler=command(["clang","--version"],build).splitlines()[0],
                  lock=lock["commitment"],checkpoint=sha(pico),native_restore_each_step=True)
    key = digest(canonical(result))
    for panel in LOCKED:
        batches = []
        for start, episodes, frames, changed, payload in inputs(folder,panel,limit):
            header = struct.pack("<4sII",b"RBC1",episodes,frames)
            raw = header+pico.read_bytes()+payload
            block = digest(raw)
            seconds = {}
            with tempfile.TemporaryDirectory(dir=folder) as temp:
                path = Path(temp)/"inputs.bin"
                path.write_bytes(raw)
                for name,(argv,_) in targets.items():
                    marker = folder/"checks"/key/panel/block/(name+".json")
                    if not marker.exists():
                        if not on_power():
                            raise RuntimeError("AC required, resume this command")
                        elapsed = execute(name,argv,path,build,episodes,frames)
                        save(marker,dict(key=key,block=block,name=name,seconds=elapsed))
                    rec = read(marker)
                    if (rec["key"],rec["block"],rec["name"])!=(key,block,name):
                        raise ValueError("stale partial audit")
                    seconds[name] = rec["seconds"]
            batches.append(dict(start=start,sha256=block,episodes=episodes,ticks=frames,
                                interventions=changed,elapsed=seconds))
            print(panel,start,episodes,frames,"matched",flush=True)
        counts = {k:sum(b[k] for b in batches) for k in ("episodes","ticks","interventions")}
        report = read(ROOT/f"reports/{panel}.json")
        if not limit and (counts["episodes"],counts["ticks"],counts["interventions"])!=(
                report["episodes"],report["ticks"],len(report["interventions"])):
            raise ValueError("incomplete totals")
        result["panels"][panel] = dict(**counts,seal=report["seal"],batches=batches)
    result["host"] = system()
    return result


if __name__=="__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--folder",type=Path,default=CACHE)
    p.add_argument("--out",type=Path)
    scope = p.add_mutually_exclusive_group(required=True)
    scope.add_argument("--first",type=int,choices=range(1,11))
    scope.add_argument("--full",action="store_true")
    args = p.parse_args()
    result = check(args.folder.resolve(),args.first)
    if args.out:
        save(args.out,result)
    print("complete",result["complete"],result["machine"],list(result["binaries"]))
