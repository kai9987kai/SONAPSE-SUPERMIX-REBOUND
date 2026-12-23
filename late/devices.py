"""Device assignment only. No trajectories or scores are used."""
import random
from cycle.devices import previous as original
from cycle.common import CONFIG as PRIOR
from bench.files import on_power, save, read, canonical, digest
from parallax.worlds import stream
from .common import SPECS, CONFIG


def previous():
    devices = original()
    for rows in read(PRIOR/"devices.json")["panels"].values():
        for _,_,a,b in rows:
            devices.add(a,b)
    if len(devices.used-{0})!=32441:
        raise ValueError("wrong retirement list")
    return devices


def draw(index, panel, spec, family, serial):
    rng=random.Random(stream(spec["seed"],"late-v1/masks/"+family,serial))
    for trial in range(1,50001):
        if family=="ordinary":
            # Draw two five-bit masks uniformly at the specified overlap.
            shared=5-spec["distance"]//2
            fields=rng.sample(range(25),10-shared)
            a=sum(1<<i for i in fields[:5])
            b=sum(1<<i for i in fields[:shared]+fields[5:])
            if (a^b)&4096 or a in index.reserved or b in index.reserved:
                continue
        else:
            lines=rng.sample((0,1,3,4),4)
            bits=[5*y+x if family=="row" else 5*x+y
                  for y,n in zip(lines,spec["stripes"]) for x in rng.sample(range(5),n)]
            # Require at least one edit on the orthogonal centre line.
            # Reversing row and column cannot recreate this family.
            if not any((i%5 if family=="row" else i//5)==2 for i in bits):
                continue
            rng.shuffle(bits)
            half=len(bits)//2
            shared=rng.sample(sorted(set(range(25))-set(bits)),5-half)
            a=sum(1<<i for i in shared+bits[:half])
            b=sum(1<<i for i in shared+bits[half:])
        if not index.near(a,b):
            index.add(a,b)
            return [family,serial,a,b],trial
    raise RuntimeError((panel,family,serial,"exhausted"))


def allocate():
    index=previous()
    panels={p:[] for p in SPECS}
    counts={p:{} for p in SPECS}
    for kind in ("structured","ordinary"):
        for name in ("confirm","repeat","development","smoke"):
            spec=SPECS[name]
            total=0
            for i in range(spec[kind]):
                if i%32==0 and not on_power():
                    raise RuntimeError("AC required to construct cohorts")
                family=("row","column")[i%2] if kind=="structured" else kind
                item,trials=draw(index,name,spec,family,i)
                panels[name].append(item)
                total+=trials
            counts[name][kind]=total
            print(name,kind,spec[kind],"devices from",total,"draws",flush=True)
    return dict(previous_masks=32441,draws=counts,panels=panels,
                fresh_masks=len(index.used-{0})-32441,identity=digest(canonical(panels)))


if __name__=="__main__":
    result=allocate()
    save(CONFIG/"devices.json",result)
    print("fresh masks", result["fresh_masks"])
