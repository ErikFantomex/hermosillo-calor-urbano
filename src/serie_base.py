import sys, json, os

import xml.etree.ElementTree as ET
import requests, certifi, numpy as np, rasterio as rio
from rasterio.warp import transform
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


def get(url, **kw):
    with requests.Session() as s:
        s.trust_env = False
        r = s.get(url, timeout=45, **kw)
        r.raise_for_status()
        return r


base = "https://planetarycomputer.microsoft.com/api/"
lon, lat = -110.96, 29.08
Path("datos").mkdir(exist_ok=True)
