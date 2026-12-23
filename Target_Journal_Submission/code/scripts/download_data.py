"""Download the public datasets used in the study and verify SHA-256 checksums.
Usage: python scripts/download_data.py [--verify-only]
Sources (all public, no registration):
  * Open Soil Spectral Library (OSSL) v1.3, per-dataset parquet files, Google Cloud bucket soilspec4gg-public
    (Safanelli et al. 2025, PLOS ONE; licence CC-BY 4.0).
  * Eigenvector Research public data sets: corn (Cargill, m5/mp5/mp6) and the IDRC 2002 shootout tablets.
Files are written under data/raw/. Checksums of the copies used in the paper are in data/checksums.json."""
import argparse, hashlib, json, os, sys, urllib.request, zipfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RAW = os.path.join(ROOT, "data", "raw")
OSSL = "https://storage.googleapis.com/soilspec4gg-public/datasets/{ds}/ossl_{tab}_v1.3.parquet"
OSSL_FILES = {"KSSL": ["soillab", "soilsite", "visnir", "mir"], "LUCAS": ["soillab", "soilsite", "visnir"],
              "ICRAF_ISRIC": ["soillab", "soilsite", "visnir", "mir"], "BESB": ["soillab", "soilsite", "visnir"],
              "Geocradle": ["soillab", "soilsite", "visnir"], "NEON": ["soillab", "soilsite", "mir"],
              "AFSIS1": ["soillab", "soilsite", "mir"], "CAF": ["soillab", "soilsite", "mir"]}
EIGEN = {"corn.mat_.zip": "https://eigenvector.com/wp-content/uploads/2019/06/corn.mat_.zip",
         "nir_shootout_2002.mat_.zip": "https://eigenvector.com/wp-content/uploads/2019/06/nir_shootout_2002.mat_.zip"}
# study 3: mango dry matter, Mendeley Data doi:10.17632/46htwnp833 (v4/v6 record), CC BY 4.0
MANGO = {"MangoDMC_NIR_Data_v4.csv": "https://data.mendeley.com/public-files/datasets/46htwnp833/files/747b2613-4d0a-4628-8aaf-8fc5547d286e/file_downloaded"}


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()


def fetch(url, dst):
    if os.path.exists(dst): return
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "avopv-research-download/1.0"})
    with urllib.request.urlopen(req) as r, open(dst + ".part", "wb") as f:
        while True:
            b = r.read(1 << 20)
            if not b: break
            f.write(b)
    os.replace(dst + ".part", dst)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--verify-only", action="store_true"); ap.add_argument("--write-checksums", action="store_true")
    a = ap.parse_args()
    targets = {}
    for ds, tabs in OSSL_FILES.items():
        for t in tabs: targets[f"ossl/{ds}/ossl_{t}_v1.3.parquet"] = OSSL.format(ds=ds, tab=t)
    for fn, url in EIGEN.items(): targets[f"eigenvector/{fn}"] = url
    for fn, url in MANGO.items(): targets[f"mango/{fn}"] = url
    if not a.verify_only:
        for rel, url in targets.items():
            print("fetch", rel); fetch(url, os.path.join(RAW, rel))
        for fn in EIGEN:
            with zipfile.ZipFile(os.path.join(RAW, "eigenvector", fn)) as z:
                for m in z.namelist():
                    if m.endswith(".mat") and not m.startswith("__MACOSX"): z.extract(m, os.path.join(RAW, "eigenvector"))
    ck_path = os.path.join(ROOT, "data", "checksums.json")
    rels = list(targets) + ["eigenvector/corn.mat", "eigenvector/nir_shootout_2002.mat"]
    got = {r: sha256(os.path.join(RAW, r)) for r in rels if os.path.exists(os.path.join(RAW, r))}
    if a.write_checksums:
        json.dump(got, open(ck_path, "w"), indent=1); print("wrote", ck_path); return
    ref = json.load(open(ck_path)); bad = [r for r in ref if got.get(r) != ref[r]]
    print(f"{len(ref) - len(bad)}/{len(ref)} files match the reference checksums")
    if bad: print("MISMATCH (upstream data may have been updated):", *bad, sep="\n  "); sys.exit(1)


if __name__ == "__main__":
    main()
