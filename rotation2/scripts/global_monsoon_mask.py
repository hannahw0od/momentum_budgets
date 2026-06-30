from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import xarray as xr
import os

path = Path("/home/users/hjwood/firstrains/imerg/yearly_monthly_rainfall/")
files = sorted(path.glob("*.nc"))

output_dir = "/home/users/hjwood/firstrains/imerg/global_monsoon_masks"
os.makedirs(output_dir, exist_ok=True)

# Calculate cumulative rain in each season for a given year
def seasonal_rain(da):
    precip_ndjfm = da.sel(month=[11, 12, 1, 2, 3]).sum("month")
    precip_mjjas = da.sel(month=[5, 6, 7, 8, 9]).sum("month")
    precip_ao = da.sel(month=[4, 10]).sum("month")
    precip_tot = precip_ndjfm + precip_mjjas + precip_ao
    return precip_ndjfm, precip_mjjas, precip_tot

# Open the file and process it
def process_file(file_path):
    with xr.open_dataset(file_path) as ds:
        da = ds["precipitation"].sel(lat=slice(-50.0, 50.0))
        return seasonal_rain(da)

if __name__ == "__main__":

    print(f"Found {len(files)} files", flush=True)

    # Run for each file
    with ProcessPoolExecutor(max_workers=6) as executor:
        results = list(executor.map(process_file, files))

    ndjfm_list, mjjas_list, tot_list= zip(*results)

    # # Calculate the mean over all years/files
    ndjfm_mean = xr.concat(ndjfm_list, dim="year").mean("year")
    mjjas_mean = xr.concat(mjjas_list, dim="year").mean("year")
    tot_mean = xr.concat(tot_list, dim="year").mean("year")

    # Criterion 1
    # Local summer precip > 55% total
    n_hem1 = mjjas_mean >= 0.55 * tot_mean
    s_hem1 = ndjfm_mean >= 0.55 * tot_mean
    global_monsoon1 = xr.where(mjjas_mean["lat"] >= 0, n_hem1, s_hem1)

    # Criterion 2
    # Local summer rate - local winter rate > 2.5 mm/day from IPCC, Wang (2011), Kitoh (2013)
    nhem2 = (mjjas_mean / 153) - (ndjfm_mean / 151.25)
    shem2 = (ndjfm_mean / 151.25) - (mjjas_mean / 153)
    global_monsoon2 = xr.where(mjjas_mean["lat"] >= 0, nhem2 > 2.5, shem2 > 2.5)

    global_monsoon_mask = global_monsoon1 & global_monsoon2

    global_monsoon_mask.to_netcdf(
        os.path.join(output_dir, "global_monsoon_mask.nc")
    )

    global_monsoon1.to_netcdf(
        os.path.join(output_dir, "monsoon_mask_55percent.nc")
    )

    global_monsoon2.to_netcdf(
        os.path.join(output_dir, "monsoon_mask_2.5mm.nc")
    )

    mjjas_mean.to_netcdf(
        os.path.join(output_dir, "mjjas_mean.nc")
    )

    ndjfm_mean.to_netcdf(
        os.path.join(output_dir, "ndjfm_mean.nc")
    )

    print(f"Wrote files to {output_dir}", flush=True)