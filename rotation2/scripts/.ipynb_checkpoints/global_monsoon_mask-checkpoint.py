from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import xarray as xr
import os

path = Path("/home/users/hjwood/firstrains/imerg/yearly_monthly_rainfall/")
files = sorted(path.glob("*.nc"))

# path = "/home/users/hjwood/firstrains/imerg/yearly_monthly_rainfall"
# files = sorted(path.glob("*.nc"))

output_dir = "/home/users/hjwood/firstrains/imerg/global_monsoon_masks"
os.makedirs(output_dir, exist_ok=True)

# Calculate cumulative rain in each season for a given year
def seasonal_rain(da):
    precip_djf = da.sel(month=[12, 1, 2]).sum("month")
    precip_mam = da.sel(month=[3, 4, 5]).sum("month")
    precip_jja = da.sel(month=[6, 7, 8]).sum("month")
    precip_son = da.sel(month=[9, 10, 11]).sum("month")

    precip_tot = precip_djf + precip_mam + precip_jja + precip_son
    return precip_djf, precip_jja, precip_tot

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

    djf_list, jja_list, tot_list = zip(*results)

    # Calculate the mean over all years/files
    djf_mean = xr.concat(djf_list, dim="year").mean("year")
    jja_mean = xr.concat(jja_list, dim="year").mean("year")
    tot_mean = xr.concat(tot_list, dim="year").mean("year")

    # Criterion 1
    # Local summer precip > 55% total
    n_hem1 = jja_mean >= 0.55 * tot_mean
    s_hem1 = djf_mean >= 0.55 * tot_mean
    global_monsoon1 = xr.where(jja_mean["lat"] >= 0, n_hem1, s_hem1)

    # Criterion 2
    # Local summer rate - local winter rate > 2 mm/day
    nhem2 = (jja_mean / 92) - (djf_mean / 90.25)
    shem2 = (djf_mean / 90.25) - (jja_mean / 92)
    global_monsoon2 = xr.where(jja_mean["lat"] >= 0, nhem2 > 2, shem2 > 2)

    global_monsoon_mask = global_monsoon1 & global_monsoon2

    global_monsoon_mask.to_netcdf(
        os.path.join(output_dir, "global_monsoon_mask.nc")
    )

    global_monsoon1.to_netcdf(
        os.path.join(output_dir, "monsoon_mask_55percent.nc")
    )

    global_monsoon2.to_netcdf(
        os.path.join(output_dir, "monsoon_mask_2mm.nc")
    )

    jja_mean.to_netcdf(
        os.path.join(output_dir, "jja_mean.nc")
    )

    djf_mean.to_netcdf(
        os.path.join(output_dir, "djf_mean.nc")
    )

    print(f"Wrote files to {output_dir}", flush=True)