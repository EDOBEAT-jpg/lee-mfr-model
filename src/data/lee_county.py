"""Load and filter Lee County parcel data.

Field names verified against Parcels.dbf schema, May 2026.
"""

from __future__ import annotations
import geopandas as gpd
import pandas as pd
from pathlib import Path


# ---------------------------------------------------------------------------
# Actual field names from LCPA shapefile (verified May 2026)
# ---------------------------------------------------------------------------
RENAME = {
    "STRAP":      "parcel_id",
    "FOLIOID":    "folio_id",
    "DORCODE":    "dor_code",
    "NUMUNITS":   "n_units",
    "SITEADDR":   "site_address",
    "SITEZIP":    "site_zip",
    "SITECITY":   "site_city",
    "ZONING":     "zoning",
    "JUST":       "just_value",
    "ASSESSED":   "assessed_value",
    "LAND":       "land_value",
    "BUILDING":   "building_value",
    "BLDGCOUNT":  "n_buildings",
    "MINBUILTY":  "year_built_min",
    "MAXBUILTY":  "year_built_max",
    "TOTALAREA":  "total_area",
    "HEATEDAREA": "heated_area",
    "MAXSTORIES": "stories",
    "POOL":       "pool",
    "BOATDOCK":   "boat_dock",
    "SEAWALL":    "seawall",
    "O_NAME":     "owner_name",
    "O_STATE":    "owner_state",
    "LATITUDE":   "latitude",
    "LONGITUDE":  "longitude",
    "S_1DATE":    "sale_1_date",
    "S_1AMOUNT":  "sale_1_amount",
    "S_1VI":      "sale_1_vi",
    "S_1TC":      "sale_1_tc",
    "S_1TOC":     "sale_1_toc",
    "S_2DATE":    "sale_2_date",
    "S_2AMOUNT":  "sale_2_amount",
    "S_2TC":      "sale_2_tc",
    "S_3DATE":    "sale_3_date",
    "S_3AMOUNT":  "sale_3_amount",
    "S_3TC":      "sale_3_tc",
    "S_4DATE":    "sale_4_date",
    "S_4AMOUNT":  "sale_4_amount",
    "S_4TC":      "sale_4_tc",
}

DOR_CODES_TARGET = {"03", "08"}   # 03 = 10+ units, 08 = <10 units
MIN_UNITS = 5
MAX_UNITS = 50


def load_parcels(shapefile_path: str | Path = "data/raw/lee_parcels/Parcels.shp") -> gpd.GeoDataFrame:
    """Load full parcel shapefile and rename fields to standard names."""
    print(f"Loading {shapefile_path} ...")
    gdf = gpd.read_file(shapefile_path)
    print(f"Loaded {len(gdf):,} parcels")

    gdf = gdf.rename(columns={k: v for k, v in RENAME.items() if k in gdf.columns})
    gdf = gdf.to_crs("EPSG:4326")
    return gdf


def filter_multifamily(gdf: gpd.GeoDataFrame, min_units: int = MIN_UNITS, max_units: int = MAX_UNITS) -> gpd.GeoDataFrame:
    """Filter to multifamily parcels in target unit range."""
    # Strip whitespace from dor_code
    gdf["dor_code"] = gdf["dor_code"].astype(str).str.strip()

    mf = gdf[gdf["dor_code"].isin(DOR_CODES_TARGET)].copy()
    print(f"DOR filter: {len(gdf):,} → {len(mf):,} multifamily parcels")

    mf["n_units"] = pd.to_numeric(mf["n_units"], errors="coerce")
    in_range = mf[(mf["n_units"] >= min_units) & (mf["n_units"] <= max_units)].copy()
    print(f"Unit range ({min_units}-{max_units}): {len(mf):,} → {len(in_range):,}")

    return in_range


if __name__ == "__main__":
    gdf = load_parcels()
    mf = filter_multifamily(gdf)

    print("\n=== MULTIFAMILY SAMPLE (first 5 records) ===")
    cols = ["parcel_id", "site_address", "site_zip", "dor_code", "n_units",
            "just_value", "year_built_min", "year_built_max", "heated_area",
            "sale_1_date", "sale_1_amount", "sale_1_tc",
            "boat_dock", "seawall"]
    print(mf[cols].head().to_string())

    print("\n=== SALE TC CODES (qualification) ===")
    print(mf["sale_1_tc"].value_counts(dropna=False).head(20))

    print("\n=== UNIT COUNT DISTRIBUTION ===")
    print(mf["n_units"].describe())

    print("\n=== ZIP CODE DISTRIBUTION ===")
    print(mf["site_zip"].value_counts().head(15))

    # Save filtered dataset
    out = Path("data/interim/multifamily_raw.gpkg")
    mf.to_file(out, driver="GPKG")
    print(f"\nSaved {len(mf):,} parcels to {out}")