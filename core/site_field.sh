#!/usr/bin/env bash
# Vs30 lattice; infill cap
set -e
R=69.5/74/39.5/42
SRC=${SRC:-/vsizip//vsicurl/https://earthquake.usgs.gov/static/lfs/data/vs30/vs30.zip/vs30/vs30_slope.tif}

[ -s vs30_lattice.tif ] || gdal_translate -q -ot Int16 -projwin 69.5 42 74 39.5 "$SRC" vs30_lattice.tif
if [ ! -s crust1.bnds ]; then
  curl -sSL -o crust1.tgz https://igppweb.ucsd.edu/~gabi/crust1/crust1.0.tar.gz
  tar xzf crust1.tgz crust1.bnds
fi
awk '{lat=89.5-int((NR-1)/360); lon=-179.5+((NR-1)%360);
      if (lon>=65 && lon<=79 && lat>=36 && lat<=45) print lon, lat, $3-$6}' crust1.bnds |
  gmt xyz2grd -R65.5/78.5/36.5/44.5 -I1 -Gsed1deg.nc
gmt grdsample sed1deg.nc -R$R -I0.05 -r -nc -Gsed_node.nc

gdal_translate -q -of XYZ vs30_lattice.tif /vsistdout/ |
  awk '{i=int((42-$2)/0.05+1e-6); j=int(($1-69.5)/0.05+1e-6);
        if (i<50 && j<90 && $2<=42.0001) {v=($3>899.9)?899.9:$3; s[i*90+j]+=v; n[i*90+j]++}}
       END {for (k=0; k<4500; k++) printf "%.3f %.3f %.3f\n", 69.525+0.05*(k%90), 41.975-0.05*int(k/90), s[k]/n[k]}' > vs30_mean.xyz
gmt grdtrack vs30_mean.xyz -Gsed_node.nc -nn |
  awk '{printf "%.3f %.3f %.1f\n", $1, $2, ($4>2 && $3>400) ? 400 : $3}' > vs30_nodes.xyz
wc -l < vs30_nodes.xyz
