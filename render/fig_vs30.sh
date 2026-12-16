#!/usr/bin/env bash
# Vs30
set -e
R=69.5/74/39.5/42
J=L71.75/40.75/39/42/15c
FONT=NimbusSans-Regular
FAULTS=gem_active_faults.gmt
VS30ZIP=/vsizip//vsicurl/https://earthquake.usgs.gov/static/lfs/data/vs30/vs30.zip/vs30/vs30_slope.tif

mkdir -p ~/.gmt
grep -qs NimbusSans-Regular ~/.gmt/PSL_custom_fonts.txt || \
  printf "NimbusSans-Regular\t0.729\t0\nNimbusSans-Italic\t0.729\t0\nNimbusSans-Bold\t0.729\t0\n" >> ~/.gmt/PSL_custom_fonts.txt

[ -s vs30_window.nc ] || gdal_translate -q -ot Float32 -of netCDF -projwin 69.3 42.2 74.2 39.3 $VS30ZIP vs30_window.nc
gmt grdcut vs30_window.nc -R$R -Gvs30_cut.nc
gmt grdmath vs30_cut.nc 899.9 MIN = vs30_raw.nc
if [ ! -s crust1.bnds ]; then
  curl -sSL -o crust1.tgz https://igppweb.ucsd.edu/~gabi/crust1/crust1.0.tar.gz
  tar xzf crust1.tgz crust1.bnds
fi
if [ ! -s $FAULTS ]; then
  curl -sSL -o gaf.geojson https://raw.githubusercontent.com/GEMScienceTools/gem-global-active-faults/master/geojson/gem_active_faults_harmonized.geojson
  ogr2ogr -f OGR_GMT -spat 69 39 74.5 42.5 -clipsrc 69.5 39.5 74 42 $FAULTS gaf.geojson
fi

awk '{lat=89.5-int((NR-1)/360); lon=-179.5+((NR-1)%360);
      if (lon>=65 && lon<=79 && lat>=36 && lat<=45) print lon, lat, $3-$6}' crust1.bnds > sed1deg.xyz
gmt xyz2grd sed1deg.xyz -R65.5/78.5/36.5/44.5 -I1 -Gsed1deg.nc
gmt grdsample sed1deg.nc -Rvs30_raw.nc -nc -Gsed.nc
gmt grdmath sed.nc 2 GT vs30_raw.nc 400 GT MUL 400 vs30_raw.nc IFELSE = vs30.nc
gmt grdmath sed.nc 2 GT vs30_raw.nc 400 GT MUL SUM = ncap.nc
gmt grdinfo -C ncap.nc | awk '{print "capped nodes:", $7}'

gmt grdcut @earth_relief_15s -R$R -Grelief.nc
gmt grdgradient relief.nc -A315 -Nt0.3 -Gshade.nc
gmt grdsample vs30_raw.nc -R$R -I15s -r -nl -Gvs30_15s.nc
gmt grdfilter vs30_raw.nc -Fg8 -D2 -Gvs30_smooth.nc

cat > cities.txt <<'C'
71.67 41.00 0.15/0.10 BL N1
72.34 40.78 0.15/0.08 BL N2
71.78 40.39 0.12/-0.12 TL N3
70.94 40.53 -0.15/0.10 BR N4
71.73 40.47 -0.15/0.00 RM N5
70.63 40.13 0.15/-0.08 TL N8
69.63 40.28 -0.05/0.15 BL N6
72.80 40.53 0.15/-0.08 TL N7
C

gmt makecpt -Cturbo -G0.05/0.95 -I -T180/900 > vs30.cpt

gmt begin fig_vs30 png,pdf
  gmt set FONT_ANNOT_PRIMARY 8p,$FONT FONT_LABEL 9p,$FONT FONT 8p,$FONT FONT_TITLE 9p,$FONT \
          MAP_FRAME_TYPE plain MAP_FRAME_PEN 0.6p MAP_TICK_PEN_PRIMARY 0.4p \
          MAP_TICK_LENGTH_PRIMARY 2.5p MAP_GRID_PEN_PRIMARY 0.2p,gray45 \
          FORMAT_GEO_MAP ddd:mmF MAP_ANNOT_OBLIQUE lat_parallel \
          PS_LINE_JOIN round PS_CONVERT A+m0.2c,E600

  gmt grdimage vs30_15s.nc -R$R -J$J -Cvs30.cpt -Ishade.nc -nl
  gmt grdcontour vs30_smooth.nc -C360,760 -W0.35p,gray10 -Q150
  gmt grdcontour sed.nc -C2, -W0.7p,white,4_2:0 -Q20
  gmt coast -Di -N1/0.6p,black -A50 -Cgray88
  gmt plot $FAULTS -W0.4p,gray15
  gmt basemap -Bxa1f0.5g0.5 -Bya0.5f0.25g0.5 -BWSne

  echo "71.50 40.70 Basin" | gmt text -F+f11p,$FONT,white+jCM

  gmt plot cities.txt -i0,1 -Ss0.15c -Gwhite -W0.3p,black
  while read lo la off j nm; do
    echo "$lo $la $nm" | gmt text -F+f8p,$FONT,black+j$j -D$off
  done < cities.txt

  gmt basemap -LjBR+o0.4c/0.45c+c40.75+w50k+f+u -F+gwhite+p0.3p,gray40+c0.15c/0.1c \
      --FONT_ANNOT_PRIMARY=7p,$FONT --FONT_LABEL=7p,$FONT
  gmt basemap -TdjTR+w0.9c+l,,,N+o0.45c/0.35c -F+gwhite+p0.3p,gray40+c0.1c --FONT_TITLE=8p,$FONT

  gmt colorbar -Cvs30.cpt -DJBC+w15c/0.3c+o0/1.0c+h+eb -Bxa100f20+l"V@-S30@- (m s@+-1@+)" \
      --MAP_FRAME_PEN=0.5p
gmt end
