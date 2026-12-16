#!/usr/bin/env bash
# domain
set -e
T=${T:?ISO-3166}
R=54/76/35.3/47.2
J=D65/41/38/43/17c
FAULTS=gem_active_faults.gmt

if [ ! -s $FAULTS ]; then
  curl -sSL -o gaf.geojson https://raw.githubusercontent.com/GEMScienceTools/gem-global-active-faults/master/geojson/gem_active_faults_harmonized.geojson
  ogr2ogr -f OGR_GMT -spat 53 34.5 77 48 -clipsrc 53 34.5 77 48 $FAULTS gaf.geojson
fi
gmt grdcut @earth_relief_15s -R$R -Grelief.nc
gmt grdgradient relief.nc -A315 -Ne0.7 -Gshade.nc
gmt coast -E$T -M > mask.txt

cat > cities.txt <<'C'
69.24 41.30 N9
66.97 39.65 N13
64.42 39.77 N14
59.61 42.46 N15
60.63 41.55 N16
65.38 40.10 N17
65.79 38.86 N18
67.28 37.22 N19
67.84 40.12 N20
68.78 40.49 N21
71.67 41.00 N1
72.34 40.78 N2
71.78 40.39 N3
C
cat > city_labels.txt <<'C'
69.24 41.30 -0.15/0.10 BR N9
66.97 39.65 -0.12/-0.12 TR N13
64.42 39.77 -0.15/0.10 BR N14
59.61 42.46 0.15/0.10 BL N15
60.63 41.55 0.15/-0.10 TL N16
65.38 40.10 0.15/0.10 BL N17
65.79 38.86 0.15/-0.08 TL N18
67.28 37.22 0.15/0.08 BL N19
67.84 40.12 -0.12/-0.10 TR N20
68.78 40.49 0.12/-0.12 TL N21
71.67 41.00 -0.15/0.12 BR N1
72.34 40.78 0.15/0.08 BL N2
71.78 40.39 0.12/-0.14 TL N3
C

gmt begin fig_domain png,pdf E300
  gmt set FONT_ANNOT_PRIMARY 8p,Helvetica FONT_LABEL 9p,Helvetica \
          FONT_TITLE 11p,Helvetica MAP_FRAME_TYPE plain MAP_FRAME_PEN 0.6p \
          MAP_TICK_PEN_PRIMARY 0.5p MAP_TICK_LENGTH_PRIMARY 3p \
          MAP_GRID_PEN_PRIMARY 0.25p,gray55 FORMAT_GEO_MAP ddd:mmF \
          MAP_ANNOT_OBLIQUE lat_parallel PS_LINE_JOIN round

  gmt makecpt -Cgeo -T-1000/5500
  gmt grdimage relief.nc -Ishade.nc -R$R -J$J -C -t45
  gmt clip mask.txt
    gmt grdimage relief.nc -Ishade.nc -C
  gmt clip -C
  gmt coast -Di -W0.3p,gray25 -N1/0.5p,gray20 -Clightsteelblue2 -A100
  gmt plot mask.txt -W0.8p,black

  gmt plot $FAULTS -W0.5p,darkred

  printf "69.5 39.5\n74 39.5\n74 42\n69.5 42\n69.5 39.5\n" | gmt plot -Ap -W0.8p,blue3,-
  echo "70.75 36.55 30 260 130" | gmt plot -SE -W0.6p,purple4,4_2:0
  echo "70.75 36.55 Nest" | gmt text -F+f8p,Helvetica-Oblique,purple4=~0.8p,white+jRM -D-1.05c/0

  gmt basemap -Bxa4f1g2 -Bya2f1g2 -BWSne

  gmt plot cities.txt -Ss0.16c -Gwhite -W0.4p,black
  while read lo la off j nm; do
    echo "$lo $la $nm" | gmt text -F+f8p,Helvetica,ivory=~0.45p,black+j$j -D$off
  done < city_labels.txt

  echo "71.75 41.72 Basin" | gmt text -F+f9p,Helvetica-Bold,blue3=~0.8p,white+jCM

  gmt basemap -Lg59.5/36.55+c41+w300k+f+lkm -F+gwhite@25+p0.4p,gray40+r2p+c0.1c
  gmt basemap -TdjTL+w1.1c+l,,,N+o0.4c/0.4c --FONT_TITLE=8p,Helvetica

  gmt colorbar -DJBC+w17c/0.3c+o0/0.75c+h+e -Bxa1000f100+l"Elevation (m)" -I

  gmt inset begin -DjTR+w2.8c+o0.2c/0.2c
    gmt coast -Rg -JG64/38/2.8c -Gwheat3 -Slightsteelblue1 -W0.15p,gray40 -A5000 -Bg30 \
      --MAP_GRID_PEN_PRIMARY=0.15p,gray60 --MAP_FRAME_PEN=0.5p
    gmt coast -E$T+gred3+p0.2p
    printf "54 35.3\n76 35.3\n76 47.2\n54 47.2\n54 35.3\n" | gmt plot -Ap -W0.6p,black
  gmt inset end
gmt end
