"""Replay serialized late-search decisions on the pinned native and WebAssembly receiver.

Build products, upstream weights and serialized frame streams stay private in
.work. Only counts, target fingerprints, inventory hashes and timings ship.
"""
import argparse
from collections import Counter
import gzip
from itertools import product
import json
import os
from pathlib import Path
import struct
import subprocess
import tempfile
import time
from bench.files import ROOT, on_power, canonical, digest, save, read, sha, system
from bench.setup import check
from runtime.bridge import C, SOURCE, PILOT, FLAGS, command
from runtime.conformance import native_machine
from src.guard import FRAME
from .guard import EMPTY, advance, RULES, template
from .trial import EVENTS
from .runner import replay_item, plan
from .common import HERE, CACHE, LOCKED, REPORT
from .lock import verify

NATIVE=HERE/"native"
BUILD=CACHE/"native"
PARENT=ROOT/"cycle/native"
LIB=[SOURCE/"parallax.c",C/"rebound.c",C/"adapter.c",PARENT/"cycle.c",PARENT/"receiver.c",
     NATIVE/"late.c",NATIVE/"adapter_late.c"]
SOURCES=[*LIB,NATIVE/"verify.c"]
OPTIONS=[*FLAGS,"-I",C,"-I",PARENT]


def compile_cpu(directory,machine):
    result={}
    if os.name!="nt":
        for name,flags in (("native",[]),("sanitized",["-fsanitize=address,undefined","-fno-sanitize-recover=all"])):
            command(["clang",*OPTIONS,*flags,*SOURCES,"-lm","-o",name],directory)
            result[name]=dict(emulated=False,sanitized=bool(flags),binary=name)
        return result
    (directory/"kernel.def").write_text("LIBRARY KERNEL32.dll\nEXPORTS\nExitProcess\nReadFile\nGetStdHandle\n")
    (directory/"ucrt.def").write_text("LIBRARY ucrtbase.dll\nEXPORTS\nexpf\ntanhf\nmemcpy\nmemmove\nmemset\nmemcmp\n")
    architectures=["arm64","x64"] if machine["os"]=="arm64" else ["x64"]
    for arch in architectures:
        target="aarch64" if arch=="arm64" else "x86_64"
        for dll in ("kernel","ucrt"):
            command(["llvm-lib","/def:"+dll+".def","/machine:"+arch,"/out:"+dll+".lib"],directory)
        for san in (False,True):
            label=arch+("-ubsan" if san else "")
            opt=["-fsanitize=undefined,bounds","-fsanitize-trap=all"] if san else []
            flags=["--target="+target+"-pc-windows-msvc",*OPTIONS,*opt,"-nostdlib","-ffreestanding",
                   "-DPX_FREESTANDING","-fno-stack-protector","-fstack-usage","-c"]
            for f in SOURCES:
                warning=["-Wconversion","-Wshadow"] if f.parent==NATIVE else []
                command(["clang",*flags,*warning,f,"-o",f.stem+".obj"],directory)
            command(["lld-link","/entry:start","/subsystem:console","/nodefaultlib","/timestamp:0",
                     "/out:"+label+".exe",*[f.stem+".obj" for f in SOURCES],"kernel.lib","ucrt.lib"],directory)
            entry=dict(binary=label+".exe",emulated=arch!=machine["os"],sanitized=san)
            if not san:
                entry["object_sizes"]={name:command(["llvm-size","-A",name+".obj"],directory)
                                       for name in ("late","adapter_late","cycle","rebound","receiver")}
                entry["stack_frames"]={name:[s.split("\t")[0].split(":")[-1]+"\t"+"\t".join(s.split("\t")[1:])
                                    for s in (directory/(name+".su")).read_text().splitlines()]
                                    for name in ("late","adapter_late","cycle","rebound","receiver")}
            result[label]=entry
    return result


def build_wasm(directory):
    exports=["px_size","px_unpack","px_init","px_reset","rb_px_step_v1","rb_px_cycle",
             "rb_cycle_reset","rb_cycle_step","rb_cycle_restore","rb_px_late",
             "rb_late_reset","rb_late_step","rb_late_restore","__heap_base"]
    command(["clang","--target=wasm32",*OPTIONS,"-ffreestanding","-DPX_FREESTANDING",
             "-nostdlib",*LIB,"-Wl,--no-entry,--allow-undefined,--strip-all,--export-memory",
             *["-Wl,--export="+k for k in exports],"-o","late-private.wasm"],directory)
    return dict(node=command(["node","-v"],directory),arch=command(["node","-p","process.arch"],directory),
                binary="late-private.wasm")


def reference_vectors():
    buf=bytearray()
    counts=Counter()
    def emit(s,obs,a,m):
        try:
            if not 1<=m<=8:
                raise ValueError("invalid mode")
            d=advance(s,obs,a,RULES[(m-1)%4],m>4)
            code=d.action+4*EVENTS.index(d.reason)
            target=d.state
            counts[d.reason]+=1
        except ValueError:
            code=255
            target=s
            counts["invalid"]+=1
        buf.extend(s+obs+bytes((a,m,code))+target)
        return target
    def sample(walls=0,prev=None,pick=0,resource=False,missing=False):
        values=[(walls>>i)&1 for i in range(25)]+[0]*30
        values[25]=int(resource)
        if missing: values[4]=-1
        if prev is not None: values[50+prev]=1
        values[54]=pick
        return FRAME.pack(*values)
    for mode in range(1,9):
        width,step=(25,4) if mode%2 else (9,2)
        # Exhaust the transition from every possible recency order, apparent
        # junction, proposal and previous-command indicator, for all 8 modes.
        prior=emit(EMPTY,sample((1<<7)|(1<<17)),0,mode)
        for block,previous in product((None,7,17,11,13),(None,0,1,2,3)):
            walls=0 if block is None else 1<<block
            obs=sample(walls,previous)
            for rank in range(1,65):
                word=(rank<<width)|template(walls,width)
                state=prior[:19]+bytes([prior[19]|4])+word.to_bytes(step,"little")+bytes(12-step)
                for action in range(4):
                    emit(state,obs,action,mode)
        for a,b in product(range(4),repeat=2):
            state=EMPTY
            for t in range(60):
                state=emit(state,sample((1<<6) if t%2 else 0),a if t%2==0 else b,mode)
            state=emit(state,sample(0,None,1,False,True),a,mode)
            for _ in range(60):
                state=emit(state,sample(0,None,0,True),b,mode)
        state=EMPTY
        for t in range(45):
            state=emit(state,sample(1<<(6,8,11,12,16,18,17,7,13)[t%9],(t+1)%4,
                         int(t in (4,8,12,16)),t%5==1,t in (7,21)),t%4,mode)
        emit(state,sample(),2,mode%8+1)
        for i in range(32):
            emit(state[:i]+b"\xff"+state[i+1:],bytes(220),0,mode)
    for i in range(55):
        for v in (1.,-1.,0.,-0.,.5,float("inf"),float("nan")):
            values=[0.]*55
            values[i]=v
            emit(EMPTY,FRAME.pack(*values),1,1)
    for a,m in ((4,2),(255,1),(1,0),(1,9)):
        emit(EMPTY,bytes(220),a,m)
    emit(EMPTY,FRAME.pack(*([0]*50+[1,1,0,0,0])),1,2)
    size=sum(counts.values())
    if size*287!=len(buf) or not all(counts[k] for k in (*EVENTS,"invalid")):
        raise ValueError("bad guard corpus")
    return struct.pack("<4sII",b"AG32",size,0)+buf,dict(records=size,**counts)


def execute(directory,label,target,file,n,frames=None):
    t=time.perf_counter()
    binary=directory/target["binary"]
    if label=="wasm":
        data=json.loads(command(["node",NATIVE/"check.cjs",binary,file],directory))
        expected=dict(episodes=n,ticks=frames) if frames is not None else dict(vectors=n)
        if data!=expected:
            raise ValueError("Wasm coverage")
    else:
        with file.open("rb") as stream:
            proc=subprocess.run([str(binary)],cwd=directory,stdin=stream,check=False)
        if proc.returncode:
            code=proc.returncode-100
            raise ValueError(f"{label} error {proc.returncode} (vector {code}, or episode {code//600}, "
                             f"step {code//10%60}, field {code%10})")
    return time.perf_counter()-t


def reference(directory):
    check()
    machine=native_machine()
    directory.mkdir(exist_ok=True,parents=True)
    packed,counts=reference_vectors()
    file=save(directory/"vectors.bin",packed)
    engines=compile_cpu(directory,machine)
    for name,target in engines.items():
        execute(directory,name,target,file,counts["records"])
    engines["wasm"]=build_wasm(directory)
    execute(directory,"wasm",engines["wasm"],file,counts["records"])
    for v in engines.values():
        v["sha256"]=sha(directory/v["binary"])
    src={p.name:sha(p) for p in (*SOURCES,C/"rebound.h",C/"adapter.h",SOURCE/"parallax.h",
            NATIVE/"check.cjs",PARENT/"cycle.h",PARENT/"receiver.h",NATIVE/"late.h",NATIVE/"adapter_late.h",Path(__file__),HERE/"trial.py")}
    return dict(engines=engines,vectors=counts,vector_sha256=digest(packed),machine=machine,
                sources=src,checkpoint=sha(PILOT/"ascent/core28_v1.pico"),state_bytes=len(EMPTY),
                compiler=command(["clang","--version"],directory).splitlines()[0],
                native_restores_each_step=True)


def panel(name,folder,replay,build,base):
    cfg,_=plan(name)
    if cfg!=read(folder/"plan.json"):
        raise ValueError("wrong assignment")
    stamp=sha(folder/"seal.json")
    if read(replay)["seal"]!=stamp or not read(replay)["complete"]:
        raise ValueError("missing exact replay")
    cache=CACHE/"replay"/name/stamp
    identity=digest(canonical([base,stamp]))
    pico=(PILOT/"ascent/core28_v1.pico").read_bytes()
    if digest(pico)!=base["checkpoint"]:
        raise ValueError("model drift")
    batches=[]
    streams=[]
    for start in range(0,cfg["shards"],16):
        buf=bytearray()
        counts=Counter()
        for i in range(start,min(start+16,cfg["shards"])):
            meta=replay_item(folder,cfg,i,cache,stamp)
            frame=gzip.decompress((cache/f"{i:05d}.gz").read_bytes())
            if not meta or digest(frame)!=meta["stream"] or len(frame)!=8*meta["new_episodes"]+97*meta["new_ticks"]:
                raise ValueError("trace corruption")
            buf.extend(frame)
            streams.append(meta["stream"])
            counts.update({k:meta[k] for k in ("new_episodes","new_ticks","new_turns")})
        n,t=counts["new_episodes"],counts["new_ticks"]
        raw=struct.pack("<4sII",b"RBL1",n,t)+pico+buf
        h=digest(raw)
        times={}
        with tempfile.TemporaryDirectory(dir=build) as temp:
            path=Path(temp)/"inputs.bin"
            path.write_bytes(raw)
            for label,target in base["engines"].items():
                marker=CACHE/"checks"/identity/name/h/(label+".json")
                if not marker.exists():
                    if not on_power():
                        raise RuntimeError("AC interrupted. Repeat the command to resume.")
                    elapsed=execute(build,label,target,path,n,t)
                    save(marker,dict(input=h,identity=identity,target=label,seconds=elapsed))
                m=read(marker)
                if (m["input"],m["identity"],m["target"])!=(h,identity,label):
                    raise ValueError("stale check")
                times[label]=m["seconds"]
        batches.append(dict(start=start,sha256=h,elapsed=times,**counts))
        print(name,start,n,t,"checked",flush=True)
    if digest(canonical(streams))!=read(replay)["stream"]:
        raise ValueError("different full replay")
    sums={k:sum(b[k] for b in batches) for k in ("new_episodes","new_ticks","new_turns")}
    if not all(read(replay)[k]==v for k,v in sums.items()):
        raise ValueError("different counts")
    return dict(seal=stamp,batches=batches,**sums)


def run(full):
    if not on_power():
        raise RuntimeError("connect mains power")
    out=reference(BUILD)
    if full:
        out["commitment"]=verify()["commitment"]
    data={}
    for name in (LOCKED if full else ("smoke",)):
        data[name]=panel(name,REPORT/"runs"/name,REPORT/f"{name}-replay.json",BUILD,out)
    return dict(**out,panels=data,complete=full,host=system())


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=Path)
    scope=p.add_mutually_exclusive_group(required=True)
    scope.add_argument("--full",action="store_true")
    scope.add_argument("--smoke",action="store_true")
    a=p.parse_args()
    data=run(a.full)
    if a.out:
        save(a.out,data)
    print("Verified",data["vectors"],list(data["engines"]))
