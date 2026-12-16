#!/usr/bin/env bash
# sedimentary infill
set -e
R=69.5/74/39.5/42
W=14
J=L71.75/40.75/39/42/${W}c
ZMAX=6000; JZ=1.6
AZ=180; EL=42; P=$AZ/$EL
FAULTS=gem_active_faults.gmt
FONT=NimbusSans-Regular

mkdir -p ~/.gmt
grep -qs NimbusSans-Regular ~/.gmt/PSL_custom_fonts.txt || \
  printf "NimbusSans-Regular\t0.729\t0\nNimbusSans-Italic\t0.729\t0\nNimbusSans-Bold\t0.729\t0\n" >> ~/.gmt/PSL_custom_fonts.txt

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

gmt grdcut @earth_relief_15s -R$R -Grelief_raw.nc
gmt grdfilter relief_raw.nc -Fg3 -D2 -Grelief.nc
gmt grdgradient relief.nc -A315 -Nt0.55 -Gshade.nc
gmt grdsample sed1deg.nc -R$R -I15s -r -nc -Gsed_raw.nc
gmt grdclip sed_raw.nc -Sb0/0 -Gsed.nc

drape () { gmt grdtrack -Grelief.nc -s | awk '/^>/{print;next}{print $1,$2,$3+40}'; }
drape < $FAULTS > faults3d.txt
gmt coast -R$R -N1 -Di -M | drape > borders3d.txt
awk 'BEGIN{for(x=70;x<=73.5;x+=0.5){print ">";for(y=39.5;y<=42.0001;y+=0.01)print x,y}
           for(y=40;y<=41.5;y+=0.5){print ">";for(x=69.5;x<=74.0001;x+=0.01)print x,y}}' | drape > grat3d.txt

proj2d () {
  gmt mapproject -R$R -J$J | awk -v e=$EL -v jz=$JZ -v zm=$ZMAX '{
    pi=atan2(0,-1); X=$1; Y=$2*sin(e*pi/180)+($3/zm*jz)*cos(e*pi/180);
    t=""; for(i=4;i<=NF;i++) t=t" "$i; print X, Y t}'
}
cat > cities.txt <<'C'
71.67 41.00 N1
72.34 40.78 N2
71.78 40.39 N3
70.94 40.53 N4
71.73 40.47 N5
C
gmt grdtrack cities.txt -Grelief.nc | awk '{print $1,$2,$3+40,$4}' > cities3d.txt
proj2d < cities3d.txt > cities2d.txt

cat > ranges.txt <<'C'
70.70 41.75 Range A
70.15 41.05 Range B
73.55 41.30 Range C
72.30 39.75 Range D
C
gmt grdtrack ranges.txt -Grelief.nc | awk '{print $1,$2,$3+300,$4" "$5}' | proj2d > ranges2d.txt

for lat in 39.5 40 40.5 41 41.5 42; do
  lab=$(awk -v v=$lat 'BEGIN{d=int(v); m=(v-d)*60; printf "%d@.%02d\047N", d, m}')
  echo "69.5 $lat 0 $lab"
done | proj2d > lat2d.txt
for lon in 70 71 72 73 74; do echo "$lon 39.5 0 ${lon}@.E"; done | proj2d > lon2d.txt

gmt makecpt -Ctopo -G-6000/2500 -T0/8 > sed.cpt

gmt begin fig_sediment_3d png,pdf E600
  gmt set FONT_ANNOT_PRIMARY 8p,$FONT FONT_LABEL 9p,$FONT FONT 8p,$FONT \
          MAP_FRAME_TYPE plain MAP_FRAME_PEN 0.6p MAP_TICK_PEN_PRIMARY 0.4p \
          MAP_TICK_LENGTH_PRIMARY 2.5p PS_LINE_JOIN round PS_LINE_CAP round \
          PS_CONVERT A+m0.2c,E600

  gmt grdview relief.nc -R$R/0/$ZMAX -J$J -JZ${JZ}c -p$P -Gsed.nc -Csed.cpt -Ishade.nc \
      -Qi600 -N0+ggray93 -Bxf0.5 -Byf0.25 -Bwsne
  gmt plot3d grat3d.txt    -p$P -W0.2p,gray50
  gmt plot3d borders3d.txt -p$P -W0.6p,black
  gmt plot3d faults3d.txt  -p$P -W0.45p,darkred
  gmt plot3d cities3d.txt  -p$P -i0,1,2 -Ss0.14c -Gwhite -W0.3p,black

  gmt basemap -R0/$W/0/10 -JX${W}c/10c -B+n
  awk '$3!="N5"' cities2d.txt | gmt text -F+f8p,$FONT,black+jLM -D0.14c/0.06c -N
  awk '$3=="N5"' cities2d.txt | gmt text -F+f8p,$FONT,black+jRM -D-0.14c/0.06c -N
  gmt text ranges2d.txt -F+f9p,NimbusSans-Italic,black+jCM -N
  gmt text lat2d.txt -F+f8p,$FONT,black+jRM -D-0.15c/0 -N
  gmt text lon2d.txt -F+f8p,$FONT,black+jTC -D0/-0.15c -N

  gmt colorbar -Csed.cpt -Dx$(awk -v w=$W 'BEGIN{print w/2}')c/-1.2c+w12c/0.3c+h+jTC \
      -Bxa1f0.5+l"Sediment thickness (km)" --MAP_FRAME_PEN=0.5p --MAP_TICK_PEN_PRIMARY=0.4p
gmt end
