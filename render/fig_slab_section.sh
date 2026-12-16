#!/usr/bin/env bash
# A-A' transect
set -e
A=70.44/35.7; B=71.67/41.2; W=50
FONT=NimbusSans-Regular

mkdir -p ~/.gmt
grep -qs NimbusSans-Regular ~/.gmt/PSL_custom_fonts.txt || \
  printf "NimbusSans-Regular\t0.729\t0\nNimbusSans-Italic\t0.729\t0\nNimbusSans-Bold\t0.729\t0\n" >> ~/.gmt/PSL_custom_fonts.txt

if [ ! -s hypocentres.csv ]; then
  python3 ../core/acquire_hypocentres.py raw
  python3 ../core/homogenise.py raw
fi
if [ ! -s crust1.bnds ]; then
  curl -sSL -o crust1.tgz https://igppweb.ucsd.edu/~gabi/crust1/crust1.0.tar.gz
  tar xzf crust1.tgz crust1.bnds
fi

tail -n +2 hypocentres.csv | awk -F, '{print $2, $3, $4, $5}' |
  gmt project -C$A -E$B -W-$W/$W -Lw -Q -Fpz | sort -k3,3gr > sec.txt
L=$(gmt project -C$A -E$B -G1 -Q | tail -1 | awk '{print int($3+0.5)}')
echo "profile length: $L km; events in swath: $(wc -l < sec.txt)"
awk '$2>=70' sec.txt | wc -l | awk '{print "intermediate-depth events in swath:", $1}'

gmt project -C$A -E$B -G1 -Q > track.txt
gmt grdcut @earth_relief_15s -R69.5/73/35.5/42 -Grelief.nc
gmt grdtrack track.txt -Grelief.nc -o2,3 > topo.txt
{ echo "0 -1000"; cat topo.txt; echo "$L -1000"; } > topo_fill.txt

awk '{lat=89.5-int((NR-1)/360); lon=-179.5+((NR-1)%360);
      if (lon>=66 && lon<=76 && lat>=34 && lat<=44) print lon, lat, -$9}' crust1.bnds > moho.xyz
gmt xyz2grd moho.xyz -R66.5/75.5/34.5/43.5 -I1 -Gmoho.nc
gmt grdtrack track.txt -Gmoho.nc -nl -o2,3 > moho_track.txt

for t in a b; do
  : > slab_$t.txt
  for g in slab_${t}.grd; do
    [ -s "$g" ] && gmt grdtrack track.txt -G"$g" -o2,3 -s | awk '$2+0<0 {print $1, -$2}' > slab_$t.txt
  done
  [ -s slab_$t.txt ] && gmt info -C slab_$t.txt | awk -v t=$t '{printf "%s slab: %.0f-%.0f km from A, %.0f-%.0f km deep\n", t, $1, $2, $3, $4}'
done

printf "71.78 40.39 N3\n71.67 41.00 N1\n" | gmt project -C$A -E$B -Q -Fpz > cities_p.txt
read V0 V1 < <(awk '$2<1000 && $1>350' topo.txt | gmt info -C -o0,1)
echo "valley segment: $V0-$V1 km"

gmt makecpt -Cseis -T4/8 -I > mw.cpt

gmt begin fig_slab_section png,pdf
  gmt set FONT_ANNOT_PRIMARY 8p,$FONT FONT_LABEL 9p,$FONT FONT 8p,$FONT FONT_TAG 8p,$FONT \
          MAP_FRAME_TYPE plain MAP_FRAME_PEN 0.6p MAP_TICK_PEN_PRIMARY 0.4p \
          MAP_TICK_LENGTH_PRIMARY 2.5p MAP_TICK_LENGTH_SECONDARY 1.5p \
          MAP_GRID_PEN_PRIMARY 0.2p,gray75 PS_LINE_JOIN round PS_CONVERT A+m0.2c,E600

  H=$(echo "$L" | awk '{printf "%.2f", 16*300/$1}')
  gmt subplot begin 2x1 -Fs16c/2.4c,16c/${H}c -M0.15c -A+o0.1c/0.1c+jTL
    gmt subplot set 0
    gmt basemap -R0/$L/-500/6000 -JX? -Bxa100f20 -Bya2000f500+l"Elev. (m)" -BWsne
    gmt plot topo_fill.txt -Ggray75 -W0.4p,gray25
    awk -v a=$V0 -v b=$V1 'BEGIN{print a, 2200; print b, 2200}' | gmt plot -W0.5p,black
    awk -v a=$V0 -v b=$V1 'BEGIN{print a, 2200; print a, 1700; print ">"; print b, 2200; print b, 1700}' | gmt plot -W0.5p,black
    awk -v a=$V0 -v b=$V1 'BEGIN{print (a+b)/2, 2400, "Basin"}' | gmt text -F+f8p,$FONT,black+jBC
    echo "100 5000 Orogen" | gmt text -F+f8p,$FONT,black+jBC
    while read p nm; do
      z=$(awk -v p=$p 'BEGIN{d=1e9} {if (($1-p)^2<d){d=($1-p)^2; z=$2}} END{print z}' topo.txt)
      echo "$p $z" | gmt plot -Si0.18c -Gwhite -W0.4p,black -D0/0.1c
      echo "$p $z $nm" | gmt text -F+f7p,$FONT,black+jBR -D0.05c/0.22c
    done < cities_p.txt
    echo "0 6000 A"  | gmt text -F+f9p,$FONT,black+jBC -D0/0.08c -N
    echo "$L 6000 A'" | gmt text -F+f9p,$FONT,black+jBC -D0/0.08c -N

    gmt subplot set 1
    gmt basemap -R0/$L/0/300 -JX?/-? -Bxa100f20g100+l"Distance from A (km)" \
        -Bya50f10g50+l"Depth (km)" -BWSne
    awk '{s=0.05+0.05*($3-4)^1.6; print $1, $2, $3, s}' sec.txt | gmt plot -Sc -Cmw.cpt -W0.1p,gray20
    gmt plot moho_track.txt -W0.6p,black
    for t in a b; do
      [ -s slab_$t.txt ] && gmt plot slab_$t.txt -W0.7p,black,4_2:0 || true
    done
    [ -s slab_a.txt ] && awk 'BEGIN{d=1e9} {if (($2-270)^2<d){d=($2-270)^2; x=$1; z=$2}} END{print x, z, "Slab A"}' slab_a.txt |
      gmt text -F+f7p,$FONT,black+jML -D0.25c/0 || true
    [ -s slab_b.txt ] && awk 'BEGIN{d=1e9} {if (($2-80)^2<d){d=($2-80)^2; x=$1; z=$2}} END{print x, z, "Slab B"}' slab_b.txt |
      gmt text -F+f7p,$FONT,black+jML -D0.2c/0 || true
    awk '$1==40{printf "%s %s Moho (CRUST1.0)\n", $1, $2}' moho_track.txt | gmt text -F+f7p,$FONT,black+jBL -D0/0.08c
    gmt colorbar -Cmw.cpt -DJRM+w6c/0.25c+o0.35c/0+eb -Bxa0.5f0.1 -By+l"Mw" --MAP_FRAME_PEN=0.4p
  gmt subplot end
gmt end
