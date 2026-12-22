"""Read real Sentinel COG windows to a common 10 m UTM grid; never silently fill failed reads."""
from pathlib import Path
import json
import math
import numpy as np
import rasterio
from rasterio.enums import Resampling
from rasterio.vrt import WarpedVRT
from rasterio.warp import transform_bounds
from rasterio.transform import from_origin
from shapely.geometry import shape, box
from src.catalog import BANDS, inventory

CRS = 'EPSG:32643'  # UTM 43N, appropriate for Malé
PIXEL = 10
CLEAR_SCL = (4, 5, 6)
NODATA = -9999.0


def grid(bbox):
    l, b, r, t = transform_bounds('EPSG:4326', CRS, *bbox, densify_pts=21)
    l, b = math.floor(l/PIXEL)*PIXEL, math.floor(b/PIXEL)*PIXEL
    r, t = math.ceil(r/PIXEL)*PIXEL, math.ceil(t/PIXEL)*PIXEL
    return {'crs': CRS, 'transform': from_origin(l, t, PIXEL, PIXEL),
            'width': int((r-l)/PIXEL), 'height': int((t-b)/PIXEL)}


def read_asset(asset, target):
    href=asset['href']
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR', GDAL_HTTP_TIMEOUT='60',
                      GDAL_HTTP_MAX_RETRY='2', GDAL_HTTP_RETRY_DELAY='2'):
        with rasterio.open(href) as src:
            with WarpedVRT(src, **target, resampling=Resampling.nearest,
                           src_nodata=src.nodata if src.nodata is not None else 0,
                           nodata=0) as vrt:
                return vrt.read(1, masked=True)


def reflectance(raw, asset):
    meta=asset.get('raster:bands', [{}])[0]
    if 'scale' not in meta or 'offset' not in meta:
        raise ValueError(f'Missing explicit scale/offset metadata: {asset["href"]}')
    data=raw.astype('float32').filled(np.nan)
    return data * float(meta['scale']) + float(meta['offset'])


def candidates(snapshot):
    by_id={f['id']:f for f in snapshot['features']}
    aoi=box(*snapshot['query']['bbox'])
    seen=set()
    for row in inventory(snapshot):
        f=by_id[row['id']]
        if not row['eligible_bbox'] or not f.get('geometry') or not shape(f['geometry']).covers(aoi):
            continue
        day=(row['datetime'] or '')[:10]
        if day in seen:
            continue
        seen.add(day)
        yield f


def choose_scene(snapshot, n=5):
    target=grid(snapshot['query']['bbox'])
    evaluated=[]
    for f in list(candidates(snapshot))[:n]:
        scl=read_asset(f['assets']['scl'],target).filled(0)
        clear=float(np.isin(scl,CLEAR_SCL).mean())
        evaluated.append((clear, f))
        print(f'{f["id"]}: AOI clear fraction {clear:.1%}')
    if not evaluated:
        raise RuntimeError('No candidate covers complete AOI')
    clear, item=max(evaluated, key=lambda x:x[0])
    if clear < .70:
        raise RuntimeError('Less than 70% clear pixels: extend search period or increase candidate count')
    return item, [{'id':f['id'],'aoi_clear_fraction':v} for v,f in evaluated]


def prepare_snapshot(snapshot, folder, n=5):
    folder=Path(folder); folder.mkdir(parents=True,exist_ok=True)
    target=grid(snapshot['query']['bbox'])
    item, checks=choose_scene(snapshot,n)
    scl=read_asset(item['assets']['scl'],target).filled(0)
    valid=np.isin(scl,CLEAR_SCL)
    arrays=[]
    for band in BANDS[:-1]:
        a=reflectance(read_asset(item['assets'][band],target),item['assets'][band])
        valid &= np.isfinite(a)
        arrays.append(a)
    for a in arrays: a[~valid]=NODATA
    stack=folder/'sentinel2_reflectance.tif'
    tmp=folder/'sentinel2_reflectance.tmp.tif'
    with rasterio.open(tmp,'w',driver='GTiff',**target,count=len(arrays),
                       dtype='float32',nodata=NODATA,compress='deflate',tiled=True) as dst:
        for i,(band,a) in enumerate(zip(BANDS[:-1],arrays),1):
            dst.write(a,i);dst.set_band_description(i,band)
        dst.update_tags(source_item=item['id'],collection=item.get('collection','sentinel-2-l2a'))
    tmp.replace(stack)
    with rasterio.open(folder/'scl.tif','w',driver='GTiff',**target,count=1,
                       dtype='uint8',nodata=0,compress='deflate',tiled=True) as dst:
        dst.write(scl.astype('uint8'),1)
    provenance={'item':item,'query':snapshot['query'],'candidate_checks':checks,
                'grid':{'crs':CRS,'resolution_m':PIXEL,'width':target['width'],'height':target['height']},
                'valid_pixel_fraction':float(valid.mean()),'clear_scl_classes':list(CLEAR_SCL),
                'resampling':'nearest; SWIR and SCL native 20m, output grid 10m, no added spatial detail',
                'reflectance':'DN * asset raster:bands scale + offset'}
    (folder/'scene_provenance.json').write_text(json.dumps(provenance,indent=2),encoding='utf-8')
    return stack, provenance
