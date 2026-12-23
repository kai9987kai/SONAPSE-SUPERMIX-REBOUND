"""Small portably serialized artifacts. A completed result is write-once."""
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import sys
import sysconfig
import tempfile
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def sha(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def read(path):
    return json.loads(Path(path).read_bytes())


def save(path, data):
    """Atomic create, never replace an existing nonidentical receipt."""
    path = Path(path)
    if not isinstance(data, bytes):
        data = (json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    path.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False, suffix=".part") as tmp:
        tmp.write(data)
        tmp.flush()
        os.fsync(tmp.fileno())
    try:
        try:
            os.link(tmp.name, path)
        except FileExistsError:
            if path.read_bytes() != data:
                raise ValueError(f"refusing to replace {path}")
    finally:
        Path(tmp.name).unlink()
    return path


def utc():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def on_power():
    if os.name == "nt":
        import ctypes
        status = (ctypes.c_ubyte * 12)()
        return bool(ctypes.windll.kernel32.GetSystemPowerStatus(status)) and status[0] == 1
    for p in Path("/sys/class/power_supply").glob("*/status"):
        if p.read_text().strip() == "Discharging":
            return False
    return True


def peak():
    if os.name == "nt":
        import ctypes as c
        class Counters(c.Structure):
            _fields_ = [("size", c.c_uint), ("faults", c.c_uint), ("peak", c.c_size_t),
                        ("rest", c.c_size_t * 7)]
        info = Counters()
        if not c.windll.psapi.GetProcessMemoryInfo(c.c_void_p(-1), c.byref(info), c.sizeof(info)):
            raise OSError("peak working set unavailable")
        return info.peak
    import resource
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == "darwin" else 1024)


def system():
    import numpy
    return dict(utc=utc(), os=platform.platform(), host_arch=platform.machine(),
                python=sys.version, process=sysconfig.get_platform(), numpy=numpy.__version__,
                free_bytes=shutil.disk_usage(ROOT).free, power=on_power(), peak_bytes=peak(),
                cpu_count=os.cpu_count(), threads=os.getenv("OPENBLAS_NUM_THREADS"))
