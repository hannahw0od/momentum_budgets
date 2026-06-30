import cdsapi
import os
from datetime import datetime

def log(msg):
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {msg}", flush=True)

# ── Configuration ─────────────────────────────────────────────────────────────

output = "//gws/ssde/j25a/firstrains/hwood/era5/"
os.makedirs(output, exist_ok=True)

VARIABLES = [
    'u_component_of_wind',
    'v_component_of_wind',
    "vertical_velocity"
]

DOMAINS = {
    "global" : {
        "area": [90, -180, -90, 180], # full globe
    }
}

PRESSURE_LEVEL = [
    "100", "125", "150",
    "175", "200", "225",
    "250", "300", "350",
    "400", "450", "500",
    "550", "600", "650",
    "700", "750", "775",
    "800", "825", "850",
    "875", "900", "925",
    "950", "975", "1000"
]

# Adjust to your desired analysis period
YEARS = [str(y) for y in range(2000, 2026)]
MONTHS = [f"{m:02d}" for m in range(1, 13)]


# ── Download ───────────────────────────────────────────────────────────────────
log("=== ERA5 Flux Download Job Started ===")
log(f"Output directory: {output}")
log(f"Variables: {VARIABLES}")
log(f"Years: {YEARS[0]} - {YEARS[-1]}")
log(f"Domains: {list(DOMAINS.keys())}")

c = cdsapi.Client()

total = len(DOMAINS) * len(VARIABLES)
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
                    'reanalysis-era5-pressure-levels-monthly-means',
                    {
                        'product_type': 'monthly_averaged_reanalysis',
                        'variable': var,
                        'pressure_level': PRESSURE_LEVEL,
                        'year': year,
                        'month': MONTHS,
                        'time': '00:00',
                        'area': domain['area'],
                        'data_format': 'netcdf',
                        'download_format': 'unarchived'
                    },
                    out_file
                )

                elapsed = (datetime.now() - t0).seconds / 60
                size_mb = os.path.getsize(out_file) / 1e6

                log(f"DONE — {size_mb:.1f} MB in {elapsed:.1f} min")

            except Exception as e:
                log(f"FAILED — {var} / {year}: {e}")
                continue

log("=== ERA5 Download Job Finished ===")
log(f"Completed {count} variable/domain combinations")

# Print summary of what's in the output directory
log("=== Output Summary ===")
for f in sorted(os.listdir(output)):
    if f.endswith('.nc'):
        full_path = os.path.join(output, f)
        size_mb = os.path.getsize(full_path) / 1e6
