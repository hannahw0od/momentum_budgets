import xarray as xr
import os
import glob
import numpy as np
from scipy.ndimage import label, generate_binary_structure
import regionmask

''' Calculate weighted mean momentum budget terms '''

# -----------------------------
# Prepare fields
# -----------------------------

# MONSOON MASK FIELD
path = "/home/users/hjwood/firstrains/imerg/global_monsoon_masks"
mask_file = os.path.join(path, "global_monsoon_mask.nc")

common_kwargs = dict(engine="h5netcdf", chunks={"month": 1, "latitude": 90, "longitude": 90})

mask_ds = xr.open_dataset(mask_file, **common_kwargs)
mask = mask_ds["__xarray_dataarray_variable__"]

# MOMENTUM BUDGET FIELDS
path = "/home/users/hjwood/firstrains/era5/monthly_momentum_budget"
fv_file = os.path.join(path, "fv.nc")
ct2_file = os.path.join(path, "coriolis_t2.nc")
dphi_file = os.path.join(path, "dphi_dx.nc")
duv_file = os.path.join(path, "duvdy.nc")
duw_file = os.path.join(path, "duwdp.nc")
dusq_file = os.path.join(path, "dusq_dx.nc")
wdu_file = os.path.join(path, "omega_dudp.nc")
udu_file = os.path.join(path, "u_dudx.nc")
vdu_file = os.path.join(path, "v_dudy.nc")

fv_ds = xr.open_dataset(fv_file, **common_kwargs)
ct2_ds = xr.open_dataset(ct2_file, **common_kwargs)
dphi_ds = xr.open_dataset(dphi_file, **common_kwargs)
duv_ds = xr.open_dataset(duv_file, **common_kwargs)
duw_ds = xr.open_dataset(duw_file, **common_kwargs)
dusq_ds = xr.open_dataset(dusq_file, **common_kwargs)
wdu_ds = xr.open_dataset(wdu_file, **common_kwargs)
udu_ds = xr.open_dataset(udu_file, **common_kwargs)
vdu_ds = xr.open_dataset(vdu_file, **common_kwargs)

# Momentum budget terms
fv = fv_ds.fv
ct2 = ct2_ds.coriolis_t2
dphi = dphi_ds.dphi_dx
duv = duv_ds.duvdy
duw = duw_ds.duwdp
dusq = dusq_ds.dusq_dx
wdu = wdu_ds.omega_dudp
udu = udu_ds.u_dudx
vdu = vdu_ds.v_dudy

fv = fv.sel(latitude=slice(50, -50))
ct2 = ct2.sel(latitude=slice(50, -50))
dphi = dphi.sel(latitude=slice(50, -50))
duv = duv.sel(latitude=slice(50, -50))
duw = duw.sel(latitude=slice(50, -50))
dusq = dusq.sel(latitude=slice(50, -50))
wdu = wdu.sel(latitude=slice(50, -50))
udu = udu.sel(latitude=slice(50, -50))
vdu = vdu.sel(latitude=slice(50, -50))

terms = [fv, ct2, dphi, duv, duw, dusq, wdu, udu, vdu]
terms = [t.transpose("month", "pressure_level", "latitude", "longitude") for t in terms]

fv, ct2, dphi, duv, duw, dusq, wdu, udu, vdu = terms
remainder = (fv + dphi + duv + duw + dusq + wdu + vdu + udu - ct2)

# -----------------------------
# Clean and split region IDs
# -----------------------------

mask_bool = mask.astype(bool).values

structure = generate_binary_structure(2, 2)
labels, n = label(mask_bool, structure=structure)

min_pixels = 10000
clean = np.zeros_like(labels)

new_id = 0
for rid in range(1, n + 1):
    comp = labels == rid
    if comp.sum() >= min_pixels:
        new_id += 1
        clean[comp] = new_id

region_ids = xr.DataArray(
    clean,
    coords=mask.coords,
    dims=mask.dims,
    name="monsoon_region",
)

# Split Asia region 8 into SAs and EAs
asia = (region_ids == 8)
lon2d, lat2d = xr.broadcast(region_ids.lon, region_ids.lat)

south_asia = asia & (lon2d < 105)
east_asia = asia & (lon2d >= 105)

new_region_ids = region_ids.where(region_ids != 8, 0)
new_region_ids = xr.where(south_asia, 8, new_region_ids)
new_region_ids = xr.where(east_asia, 9, new_region_ids)

region_info = {
    4: {"name": "SPa",  "color": "lightgreen", "hemisphere": "SH"},
    7: {"name": "NAm",  "color": "cyan",       "hemisphere": "NH"},
    5: {"name": "NSAm", "color": "lightcoral", "hemisphere": "NH"},
    1: {"name": "SAm",  "color": "gold",       "hemisphere": "SH"},
    6: {"name": "WAf",  "color": "orange",     "hemisphere": "NH"},
    2: {"name": "SAf",  "color": "red",        "hemisphere": "SH"},
    8: {"name": "SAs",  "color": "fuchsia",    "hemisphere": "NH"},
    9: {"name": "EAs",  "color": "pink",       "hemisphere": "NH"},
    3: {"name": "Aus",  "color": "dodgerblue", "hemisphere": "SH"},
}

# -----------------------------
# Regrid region mask to q grid for plotting
# -----------------------------

# Standardize the region mask to match the plotting grid
region_plot_mask_ll = new_region_ids.rename({"lat": "latitude", "lon": "longitude"})
region_plot_mask_ll = region_plot_mask_ll.reindex(
    latitude=udu.latitude,
    longitude=udu.longitude,
    method="nearest"
)

### CALCULATION ###

fields = {
    "fv": fv,
    "ct2": ct2,
    "dphi": dphi,
    "duv": duv,
    "duw": duw,
    "dusq": dusq,
    "wdu": wdu,
    "udu": udu,
    "vdu": vdu,
}

lat_w = xr.DataArray(
    np.cos(np.deg2rad(udu.latitude)),
    coords={"latitude": udu.latitude},
    dims=("latitude",),
)

weights2d = lat_w.broadcast_like(udu)
region_ids = region_plot_mask_ll.fillna(0).astype(int)

def weighted_region_mean(da, region_ids, weights, rid):
    valid = (region_ids == rid) & da.notnull()
    w = weights.where(valid)
    return (da.where(valid) * w).sum(dim=("latitude", "longitude")) / w.sum(dim=("latitude", "longitude"))

out = {}

# Calculate regional means for each budget term
for fname, da in fields.items():
    for rid, info in region_info.items():
        out[f"{fname}_{info['name']}"] = weighted_region_mean(
            da, region_ids, lat_w, rid
        )

# Calculate regional mean remainder
for rid, info in region_info.items():
    nm = info["name"]

    out[f"remainder_{nm}"] = -(
        out[f"fv_{nm}"]
        + out[f"dphi_{nm}"]
        + out[f"duv_{nm}"]
        + out[f"duw_{nm}"]
        + out[f"dusq_{nm}"]
        + out[f"wdu_{nm}"]
        + out[f"udu_{nm}"]
        + out[f"vdu_{nm}"]
        - out[f"ct2_{nm}"]
    )

result_ds = xr.Dataset(out)
result_ds.to_netcdf("av_pbudget_terms_new.nc")
