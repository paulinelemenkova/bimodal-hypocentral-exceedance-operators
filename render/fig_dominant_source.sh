#!/usr/bin/env bash
# S_k
set -e
R=69.5/74/39.5/42
FONT=NimbusSans-Regular
FAULTS=gem_active_faults.gmt

mkdir -p ~/.gmt
grep -qs NimbusSans-Regular ~/.gmt/PSL_custom_fonts.txt || \
  printf "NimbusSans-Regular\t0.729\t0\nNimbusSans-Italic\t0.729\t0\nNimbusSans-Bold\t0.729\t0\n" >> ~/.gmt/PSL_custom_fonts.txt

if [ ! -s $FAULTS ]; then
  curl -sSL -o gaf.geojson https://raw.githubusercontent.com/GEMScienceTools/gem-global-active-faults/master/geojson/gem_active_faults_harmonized.geojson
  ogr2ogr -f OGR_GMT -spat 69 39 74.5 42.5 -clipsrc 69.5 39.5 74 42 $FAULTS gaf.geojson
fi

for c in 3 4; do
  awk -v c=$c '{print $1, $2, ($c < 0 ? "NaN" : $c/10)}' share.xyz | gmt xyz2grd -R$R -I0.05 -r -fg -Gs_c$c.nc
done
gmt makecpt -Calarm.p1.1.5.cpt -T0/30/1 -Z -D > share.cpt

gmt grdcut @earth_relief_15s -R$R -Grelief.nc
gmt grdgradient relief.nc -A315 -Nt0.3 -Gshade.nc
gmt grdfilter relief.nc -Fg10 -D2 -Grelief_s.nc
for c in 3 4; do
  gmt grdsample s_c$c.nc -Rrelief.nc -nn -Gs_$c.nc
  gmt grdfilter s_c$c.nc -Fg20 -D2 -Gsf_$c.nc
done

cat > cities.txt <<'C'
71.67 41.00 N1
72.34 40.78 N2
71.78 40.39 N3
70.94 40.53 N4
C

panel() {
  gmt grdimage s_$1.nc -Cshare.cpt -Ishade.nc
  gmt grdcontour sf_$1.nc -C5 -A10+f6p,$FONT,black+u" %" -Gd5c -W0.4p,gray15 -Q30
  gmt grdcontour relief_s.nc -C1000, -W0.5p,black,4_2:0
  gmt coast -Di -N1/0.5p,black -A50 -Clightsteelblue
  gmt plot $FAULTS -W0.3p,gray25
  echo "$2" | gmt text -N -F+cTC+f8p,$FONT,black+jBC -D0/0.15c
  gmt plot cities.txt -Ss0.11c -Gwhite -W0.25p,black
  gmt text cities.txt -F+f6p,$FONT,black+jBL -D0.08c/0.05c
  echo "71.50 40.70 Basin" | gmt text -F+f7p,$FONT,black+jCM
}

gmt begin fig_dominant_source png,pdf
  gmt set FONT_ANNOT_PRIMARY 7p,$FONT FONT_LABEL 8p,$FONT FONT 7p,$FONT FONT_TITLE 8p,$FONT \
          FONT_TAG 8p,$FONT MAP_FRAME_TYPE plain MAP_FRAME_PEN 0.5p MAP_TICK_PEN_PRIMARY 0.35p \
          MAP_TICK_LENGTH_PRIMARY 2p MAP_GRID_PEN_PRIMARY 0.2p,gray45 \
          FORMAT_GEO_MAP ddd:mmF MAP_ANNOT_OBLIQUE lat_horizontal PS_LINE_JOIN round \
          PS_CONVERT A+m0.2c,E600
  gmt subplot begin 1x2 -Fs8c/5.2c -M0.3c/0.4c -A+o0.12c/0.1c+jTL -SCb -SRl \
      -Bxa1f0.5g0.5 -Bya0.5f0.25g0.5 -R$R -JL71.75/40.75/39/42/8c
    gmt subplot set 0
    panel 3 "PGA @~\263@~ 0.01 g"
    gmt subplot set 1
    panel 4 "SA(1.0 s) @~\263@~ 0.01 g"
  gmt subplot end
  gmt colorbar -Cshare.cpt -Dx4.2c/-1.15c+w8c/0.28c+h+ef -Bxa5f1+l"Share of exceedances from intermediate-depth earthquakes (%)" \
      --MAP_FRAME_PEN=0.4p --FONT_ANNOT_PRIMARY=7p,$FONT
gmt end
