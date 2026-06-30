import cdsapi
import os
from datetime import datetime

def log(msg):
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {msg}", flush=True)

# ── Configuration ─────────────────────────────────────────────────────────────

output = "/gws/ssde/j25a/firstrains/hwood/era5/"
os.makedirs(output, exist_ok=True)

VARIABLES = [
    "geopotential",
]

DOMAINS = {
    "global": {
        "area": [90, -180, -90, 180],   # full globe
    }
}

# Surface geopotential is invariant, so one date/time is sufficient
YEARS = ["2000"]
MONTHS = ["01"]
DAYS = ["01"]
TIMES = ["00:00"]

# ── Download ─────────────────────────────────────────────────────────────────

log("=== ERA5 Download Job Started ===")
log(f"Output directory: {output}")
log(f"Variables: {VARIABLES}")
log(f"Years: {YEARS[0]} - {YEARS[-1]}")
log(f"Domains: {list(DOMAINS.keys())}")

c = cdsapi.Client()

total = len(DOMAINS) * len(VARIABLES) * len(YEARS)
count = 0

for domain_name, domain in DOMAINS.items():
    for var in VARIABLES:
        for year in YEARS:

            out_file = os.path.join(
                output,
                f"{domain_name}_{var}_{year}.nc"
            )

            log(f"Checking: {domain_name} / {var} / {year}")

            if os.path.exists(out_file):
                size_mb = os.path.getsize(out_file) / 1e6
                log(f"SKIP — already exists ({size_mb:.1f} MB)")
                continue

            log(f"START downloading {var} for {year}...")
            t0 = datetime.now()

            try:
                c.retrieve(
                    "reanalysis-era5-single-levels",
                    {
                        "product_type": "reanalysis",
                        "variable": var,
                        "year": year,
                        "month": MONTHS,
                        "day": DAYS,
                        "time": TIMES,
                        "area": domain["area"],
                        "data_format": "netcdf",
                        "download_format": "unarchived",
                    },
                    out_file,
                )

                elapsed = (datetime.now() - t0).total_seconds() / 60
                size_mb = os.path.getsize(out_file) / 1e6
                count += 1

                log(f"DONE — {size_mb:.1f} MB in {elapsed:.1f} min")

            except Exception as e:
                log(f"FAILED — {var} / {year}: {e}")
                continue

log("=== ERA5 Download Job Finished ===")
log(f"Completed {count} / {total} variable/domain combinations")

# ── Output Summary ───────────────────────────────────────────────────────────

log("=== Output Summary ===")
for f in sorted(os.listdir(output)):
    if f.endswith(".nc"):
        full_path = os.path.join(output, f)
        size_mb = os.path.getsize(full_path) / 1e6
        log(f"{f:<40} {size_mb:8.1f} MB")