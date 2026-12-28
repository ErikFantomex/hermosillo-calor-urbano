from serie_base import *
from rasterio.warp import reproject, Resampling
from rasterio.windows import from_bounds
from affine import Affine

M = Affine(*np.load(next(Path("datos").glob("*.npz")))["affine"])
out = np.zeros((1000, 1000), "float32")
for x in ["111", "114"]:
    tile = "N27W" + x
    url = f"https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_{tile}_Map.tif"
    with rio.Env(
        GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",
        CURL_CA_BUNDLE=certifi.where(),
        GDAL_HTTP_MAX_RETRY="2",
    ):
        with rio.open(url) as src:
            win = (
                from_bounds(
                    max(-111.15, src.bounds.left),
                    28.91,
                    min(-110.77, src.bounds.right),
                    29.25,
                    src.transform,
                )
                .round_offsets()
                .round_lengths()
            )
            z = src.read(1, window=win)
            print(tile, z.shape, np.unique(z))
            reproject(
                (z == 50).astype("float32"),
                out,
                src_transform=src.window_transform(win),
                src_crs=src.crs,
                dst_crs="+proj=utm +zone=12 +datum=WGS84",
                dst_transform=M,
                resampling=Resampling.average,
                init_dest_nodata=False,
            )
print(out.mean())
np.savez_compressed("datos/urbano.npz", built=out, affine=tuple(M)[:6])
