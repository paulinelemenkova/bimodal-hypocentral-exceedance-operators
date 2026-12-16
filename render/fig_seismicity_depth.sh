#!/usr/bin/env bash
# hypocentral depth
set -e
R=66.5/76.5/35/43.5
J=L71.5/39.25/36.5/42/15c
FONT=NimbusSans-Regular
FAULTS=gem_active_faults_wide.gmt

mkdir -p ~/.gmt
grep -qs NimbusSans-Regular ~/.gmt/PSL_custom_fonts.txt || \
  printf "NimbusSans-Regular\t0.729\t0\nNimbusSans-Italic\t0.729\t0\nNimbusSans-Bold\t0.729\t0\n" >> ~/.gmt/PSL_custom_fonts.txt

if [ ! -s hypocentres.csv ]; then
  python3 ../core/acquire_hypocentres.py raw
  python3 ../core/homogenise.py raw
fi
if [ ! -s $FAULTS ]; then
  curl -sSL -o gaf.geojson https://raw.githubusercontent.com/GEMScienceTools/gem-global-active-faults/master/geojson/gem_active_faults_harmonized.geojson
  ogr2ogr -f OGR_GMT -spat 66 34.5 77 44 -clipsrc 66.5 35 76.5 43.5 $FAULTS gaf.geojson
fi

size() { awk -F, '{s=0.05+0.05*($5-4)^1.6; print $2,$3,$4,s,$5}'; }
tail -n +2 hypocentres.csv | size | sort -k5,5gr > events.txt
awk '$3>=70' events.txt | wc -l | awk '{print "intermediate-depth events (>=70 km):", $1}'
wc -l < events.txt | awk '{print "events plotted:", $1}'

echo "72.3 40.8" > ev1902.txt
grep '^2011-07-19T19' hypocentres.csv | awk -F, '{print $2, $3}' > ev2011.txt

gmt grdcut @earth_relief_30s -R$R -Grelief.nc
gmt grdgradient relief.nc -A315 -Nt0.6 -Gshade.nc
gmt makecpt -Cgray -T-500/6500 -G0.58/0.98 > relief.cpt
gmt makecpt -Cturbo -G0.08/1 -T0/300 > depth.cpt

awk 'BEGIN{for(x=69.5;x<=74;x+=0.05)print x,39.5; for(y=39.5;y<=42;y+=0.05)print 74,y;
           for(x=74;x>=69.5;x-=0.05)print x,42; for(y=42;y>=39.5;y-=0.05)print 69.5,y}' > window.txt

cat > cities.txt <<'C'
69.24 41.31 0.12/0.08 BL N9
68.78 38.56 0.12/0.08 BL N10
74.59 42.87 0.12/-0.08 TL N11
75.99 39.47 -0.12/0.08 BR N12
71.67 41.00 0.12/0.08 BL N1
70.94 40.53 -0.12/-0.08 TR N4
72.80 40.53 0.12/-0.08 TL N7
69.63 40.28 -0.12/-0.08 TR N6
C

gmt begin fig_seismicity_depth png,pdf
  gmt set FONT_ANNOT_PRIMARY 8p,$FONT FONT_LABEL 9p,$FONT FONT 8p,$FONT FONT_TITLE 9p,$FONT \
          MAP_FRAME_TYPE plain MAP_FRAME_PEN 0.6p MAP_TICK_PEN_PRIMARY 0.4p \
          MAP_TICK_LENGTH_PRIMARY 2.5p MAP_GRID_PEN_PRIMARY 0.2p,gray45 \
          FORMAT_GEO_MAP ddd:mmF MAP_ANNOT_OBLIQUE lat_parallel \
          PS_LINE_JOIN round PS_CONVERT A+m0.2c,E600

  gmt grdimage relief.nc -R$R -J$J -Crelief.cpt -Ishade.nc
  gmt coast -Di -N1/0.6p,black -A100 -Clightsteelblue
  gmt plot $FAULTS -W0.35p,gray25
  gmt basemap -Bxa1f0.5g1 -Bya1f0.5g1 -BWSne

  gmt plot window.txt -W0.6p,black,4_2:0 -L
  printf "70.44 35.7\n71.67 41.2\n" | gmt plot -W0.8p,black
  echo "70.44 35.7 A"   | gmt text -F+f9p,$FONT,black+jTC -D0/-0.12
  echo "71.67 41.2 A'" | gmt text -F+f9p,$FONT,black+jBR -D-0.06/0.06

  gmt plot events.txt -i0,1,2,3 -Sc -Cdepth.cpt -W0.1p,gray20

  gmt plot ev1902.txt -Sa0.42c -Gwhite -W0.5p,black
  gmt plot ev2011.txt -Sa0.42c -Gwhite -W0.5p,black
  echo "72.3 40.8 1902"   | gmt text -F+f8p,$FONT,black+jBL -D0.18/0.1
  awk '{print $1, $2, "2011"}' ev2011.txt | gmt text -F+f8p,$FONT,black+jTL -D0.2/-0.12

  echo "71.50 40.70 Basin" | gmt text -F+f9p,$FONT,white+jCM

  gmt plot cities.txt -i0,1 -Ss0.14c -Gwhite -W0.3p,black
  while read lo la off j nm; do
    echo "$lo $la $nm" | gmt text -F+f7p,$FONT,black+j$j -D$off
  done < cities.txt

  cat > mlegend.txt <<'L'
G 0.05c
H 8p,NimbusSans-Regular Mw
G 0.05c
N 4
S 0.25c c 0.05c gray70 0.1p,gray20 0.5c 4
S 0.25c c 0.10c gray70 0.1p,gray20 0.5c 5
S 0.25c c 0.20c gray70 0.1p,gray20 0.5c 6
S 0.25c c 0.34c gray70 0.1p,gray20 0.5c 7
L
  gmt legend mlegend.txt -DjBL+w3.6c+o0.3c/0.35c -F+gwhite+p0.3p,gray40+c0.1c/0.1c --FONT_ANNOT_PRIMARY=7p,$FONT
  gmt basemap -LjBR+o0.4c/0.45c+c39.25+w100k+f+u -F+gwhite+p0.3p,gray40+c0.15c/0.1c \
      --FONT_ANNOT_PRIMARY=7p,$FONT --FONT_LABEL=7p,$FONT
  gmt basemap -TdjTR+w0.9c+l,,,N+o0.45c/0.35c -F+gwhite+p0.3p,gray40+c0.1c --FONT_TITLE=8p,$FONT

  gmt colorbar -Cdepth.cpt -DJBC+w15c/0.3c+o0/1.0c+h+ef -Bxa50f10+l"Hypocentral depth (km)" \
      --MAP_FRAME_PEN=0.5p
gmt end
