import os
import xarray as xr
from google.cloud import storage
from dask.diagnostics import ProgressBar

# ERA5 Zarr dataset on Google Cloud
era5_path = "gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3"

# Open lazily with Dask
full_era5 = xr.open_zarr(
    era5_path,
    chunks="auto",
    storage_options={"token": "anon"},
)

# Scratch directory on JASMIN
SCRATCH = "/work/scratch-pw5/hjwood/miniproject/p_budget_terms"

# Make sure the directory exists
os.makedirs(SCRATCH, exist_ok=True)

# Output paths
out_zarr = os.path.join(SCRATCH, "mean_daily_u.zarr")
out_nc = os.path.join(SCRATCH, "mean_daily_u.nc")


def process_variable(ds, var_name, out_zarr, out_nc=None):

    # 1-year test
    var = ds[var_name].sel(
        time=slice("2000-01-01", "2000-12-31")
    )

    # Smaller chunks for safer groupby operations
    var = var.chunk({"time": 12})

    # Daily climatology
    mean_daily = var.groupby("time.dayofyear").mean("time")

    # Avoid inherited Zarr encoding/compressor issues
    mean_daily = mean_daily.copy()
    mean_daily.encoding = {}

    # Save Zarr
    with ProgressBar():
        mean_daily.to_zarr(
            out_zarr,
            mode="w",
            zarr_format=2,
        )

    print(f"Saved Zarr: {out_zarr}")


process_variable(
    full_era5,
    "u_component_of_wind",
    out_zarr,
)