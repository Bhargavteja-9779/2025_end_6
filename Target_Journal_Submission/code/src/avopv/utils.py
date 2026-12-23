import json, os, random, time, logging, platform, hashlib
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))           # .../code
SUB = os.path.abspath(os.path.join(ROOT, ".."))                                          # .../Target_Journal_Submission
_OUT = os.environ.get("AVOPV_OUTPUT_ROOT", SUB)   # quick mode writes under results/quick_run/ so full results are never overwritten
PATHS = {k: os.path.join(_OUT, k) for k in ["results", "figures", "tables"]}
PATHS["supplementary"] = os.path.join(SUB, "supplementary")
PATHS["raw"] = os.path.join(ROOT, "data", "raw")
PATHS["processed"] = os.path.join(ROOT, "data", "processed")
PATHS["logs"] = os.path.join(PATHS["results"], "experiment_logs")


def ensure_dirs():
    for p in PATHS.values():
        os.makedirs(p, exist_ok=True)


def set_seed(seed: int):
    random.seed(seed); np.random.seed(seed % (2**32 - 1))


def get_logger(name: str, logfile: str | None = None):
    ensure_dirs()
    lg = logging.getLogger(name)
    if not lg.handlers:
        lg.setLevel(logging.INFO)
        fmt = logging.Formatter("%(asctime)s %(name)s %(levelname)s %(message)s")
        sh = logging.StreamHandler(); sh.setFormatter(fmt); lg.addHandler(sh)
        fh = logging.FileHandler(os.path.join(PATHS["logs"], logfile or f"{name}.log")); fh.setFormatter(fmt); lg.addHandler(fh)
    return lg


def detect_hardware():
    """Report compute device. The study uses CPU-only numerical code; CUDA/MPS are detected for reporting only."""
    info = {"platform": platform.platform(), "python": platform.python_version(), "cpu_count": os.cpu_count(), "cuda": False, "mps": False}
    try:
        import torch  # optional
        info["cuda"] = bool(torch.cuda.is_available())
        info["mps"] = bool(getattr(torch.backends, "mps", None) and torch.backends.mps.is_available())
    except Exception:
        pass
    info["device_used"] = "cpu"
    return info


def save_json(obj, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(obj, f, indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))


def sha256(path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(chunk)
            if not b: break
            h.update(b)
    return h.hexdigest()


class Timer:
    def __enter__(self): self.t = time.perf_counter(); return self
    def __exit__(self, *a): self.dt = time.perf_counter() - self.t
