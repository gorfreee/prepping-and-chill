"""Reproject decadal AEMET daily normals to a compact WGS84 display grid."""
import calendar
import numpy as np
from netCDF4 import Dataset
from rasterio.features import rasterize
from rasterio.transform import from_origin
from scipy.spatial import cKDTree
from territory import CACHE, boundaries, save

WEST, NORTH, WIDTH, HEIGHT = -4.8, 43.4, 600, 450


def series(year, folder, field):
    with Dataset(CACHE/folder/f'sfcan{year}0101a{year}1231_rot_mask.nc') as ds:
        cube = ds[field][:,0].filled(np.nan)
        assert cube.shape == (365+calendar.isleap(year),240,280)
        return cube, ds['lat'][:].data, ds['lon'][:].data


def aggregate():
    # FAO 56, equations 21, 35 and 52. Interior adjustment coefficient.
    totals = np.zeros((6,240,280),dtype=float)
    for year in range(2010,2020):
        print(year,flush=True)
        lo, lat, lon = series(year,'tmin','mintemp')
        hi, y, x = series(year,'tmax','maxtemp')
        rain, yy, xx = series(year,'pcp_','precipitation')
        assert np.allclose(lat,y) and np.allclose(lon,x)
        assert np.allclose(lat,yy) and np.allclose(lon,xx)
        phi = np.deg2rad(lat)
        days = np.arange(1,len(lo)+1,dtype='float32')[:,None,None]*2*np.pi/365
        delta = .409*np.sin(days-1.39)
        sunset = np.arccos(-np.tan(phi)*np.tan(delta))
        ra = (24*60/np.pi)*.082*(1+.033*np.cos(days))*(
            sunset*np.sin(phi)*np.sin(delta)+np.cos(phi)*np.cos(delta)*np.sin(sunset))
        root = np.sqrt(np.maximum(hi-lo,0))
        avg = (hi+lo)/2
        et = np.maximum(0,.0023*(avg+17.8)*root*ra*.408)
        totals += np.stack([avg.mean(0),rain.sum(0),(hi>=35).sum(0),(lo<0).sum(0),
                            (.16*root*ra/3.6).sum(0),(rain-et).sum(0)])
    totals /= 10
    totals[0] *= 10
    return lat,lon,totals


def main():
    lat,lon,totals = aggregate()
    munis = boundaries()
    mask = rasterize(((geom,int(code)) for code,(_,geom) in munis.items()),
                     out_shape=(HEIGHT,WIDTH),transform=from_origin(WEST,NORTH,.01,.01),dtype='int32')
    save('mask',dict(w=WIDTH,h=HEIGHT,west=WEST,north=NORTH,step=.01,codes=mask.ravel().tolist()))
    cols,rows = np.meshgrid(np.arange(WIDTH//5),np.arange(HEIGHT//5))
    valid = np.isfinite(totals).all(axis=0)
    tree = cKDTree(np.c_[lat[valid],lon[valid]*.75])
    distance,indices = tree.query(np.c_[NORTH-(rows.ravel()+.5)*.05,(WEST+(cols.ravel()+.5)*.05)*.75])
    values = totals[:,valid][:,indices].T.round().astype(int)
    inside = mask.reshape(HEIGHT//5,5,WIDTH//5,5).any(axis=(1,3)).ravel()
    cells = [v.tolist() if use and d<.08 else None for use,d,v in zip(inside,distance,values)]
    print('Covered',len(cells)-cells.count(None),'of',inside.sum(),np.percentile(values[inside],[1,50,99],axis=0))
    save('climate',dict(w=WIDTH//5,h=HEIGHT//5,step=.05,west=WEST,north=NORTH,
                        fields=['temp','rain','heat','frost','solar','balance'],cells=cells))


if __name__=='__main__':
    main()
