#!/usr/bin/env bash
# CMT
set -e
R=69/74.5/39/42.5
J=L71.75/40.75/39/42/15c
FONT=NimbusSans-Regular
FAULTS=gem_active_faults_fm.gmt
ZMAX=50

mkdir -p ~/.gmt
grep -qs NimbusSans-Regular ~/.gmt/PSL_custom_fonts.txt || \
  printf "NimbusSans-Regular\t0.729\t0\nNimbusSans-Italic\t0.729\t0\nNimbusSans-Bold\t0.729\t0\n" >> ~/.gmt/PSL_custom_fonts.txt

[ -s gcmt.csv ] || python3 ../core/acquire_tensors.py gcmt.csv
if [ ! -s $FAULTS ]; then
  curl -sSL -o gaf.geojson https://raw.githubusercontent.com/GEMScienceTools/gem-global-active-faults/master/geojson/gem_active_faults_harmonized.geojson
  ogr2ogr -f OGR_GMT -spat 68.5 38.5 75 43 -clipsrc 69 39 74.5 42.5 $FAULTS gaf.geojson
fi

for s in thrust strike-slip normal oblique; do
  awk -F, -v s=$s -v z=$ZMAX 'NR>1 && $10==s && $5<=z {d=0.25+0.25*($9-4.5); print $3,$4,$5,$6,$7,$8,10*d}' \
      gcmt.csv | sort -k7,7gr > meca_$s.txt
  echo "$s: $(wc -l < meca_$s.txt)"
done
awk -F, -v z=$ZMAX 'NR>1 && $5<=z {print 1, $11}' gcmt.csv > paxes.txt
N=$(wc -l < paxes.txt); echo "shallow mechanisms: $N"

cat > ssz_neutral.cpt <<'C'
0     71/128/123   400  115/156/153
400  115/156/153   900  157/184/183
900  157/184/183  1400  199/212/211
1400 199/212/211  2000  241/241/241
2000 241/241/241  2700  223/211/204
2700 223/211/204  3400  205/183/165
3400 205/183/165  4200  185/154/126
4200 185/154/126  5500  165/124/87
B 71/128/123
F 165/124/87
N 255/255/255
C
gmt grdcut @earth_relief_15s -R$R -Grelief.nc
gmt grdgradient relief.nc -A315 -Nt0.5 -Gshade.nc

cat > cities.txt <<'C'
71.67 41.00 0.12/0.10 BL N1
72.34 40.78 0.12/0.08 BL N2
71.78 40.39 0.12/-0.10 TL N3
70.94 40.53 -0.12/0.08 BR N4
69.63 40.28 0.10/0.10 BL N6
72.80 40.53 0.12/-0.08 TL N7
C

gmt begin fig_focal_mechanisms png,pdf
  gmt set FONT_ANNOT_PRIMARY 8p,$FONT FONT_LABEL 8p,$FONT FONT 8p,$FONT FONT_TITLE 8p,$FONT \
          MAP_FRAME_TYPE plain MAP_FRAME_PEN 0.6p MAP_TICK_PEN_PRIMARY 0.4p \
          MAP_TICK_LENGTH_PRIMARY 2.5p MAP_GRID_PEN_PRIMARY 0.2p,gray45 \
          FORMAT_GEO_MAP ddd:mmF MAP_ANNOT_OBLIQUE lat_parallel \
          PS_LINE_JOIN round PS_CONVERT A+m0.2c,E600

  gmt grdimage relief.nc -R$R -J$J -Cssz_neutral.cpt -Ishade.nc
  gmt coast -Di -N1/0.6p,black -A50 -Clightsteelblue
  gmt plot $FAULTS -W0.4p,gray20
  gmt basemap -Bxa1f0.5g0.5 -Bya0.5f0.25g0.5 -BWSne

  gmt plot cities.txt -i0,1 -Ss0.14c -Gwhite -W0.3p,black
  while read lo la off j nm; do
    echo "$lo $la $nm" | gmt text -F+f7p,$FONT,black+j$j -D$off
  done < cities.txt
  echo "71.50 40.70 Basin" | gmt text -F+f10p,$FONT,white+jCM

  gmt meca meca_thrust.txt      -Sa0.5c -Gred3        -Ewhite -W0.3p,black
  gmt meca meca_strike-slip.txt -Sa0.5c -Gdodgerblue3 -Ewhite -W0.3p,black
  gmt meca meca_normal.txt      -Sa0.5c -Gorange      -Ewhite -W0.3p,black
  gmt meca meca_oblique.txt     -Sa0.5c -Gpurple3     -Ewhite -W0.3p,black

  awk -F, '$1=="2011-07-19" {print $3, $4, "2011"}' gcmt.csv |
      gmt text -F+f7p,$FONT,black+jTC -D0/-0.45c

  NT=$(wc -l < meca_thrust.txt); NS=$(wc -l < meca_strike-slip.txt)
  NN=$(wc -l < meca_normal.txt); NO=$(wc -l < meca_oblique.txt)
  cat > legend.txt <<L
N 7
S 0.2c c 0.25c red3 0.3p,black 0.4c Thrust ($NT)
S 0.2c c 0.25c dodgerblue3 0.3p,black 0.4c Strike-slip ($NS)
S 0.2c c 0.25c orange 0.3p,black 0.4c Normal ($NN)
S 0.2c c 0.25c purple3 0.3p,black 0.4c Oblique ($NO)
S 0.25c c 0.375c white 0.3p,black 0.55c Mw 5
S 0.35c c 0.625c white 0.3p,black 0.78c Mw 6
S 0.47c c 0.875c white 0.3p,black 1.02c Mw 7
L
  gmt legend legend.txt -DJBC+w15c+o0/0.9c -F+gwhite+p0.3p,gray40+c0.1c/0.1c --FONT_ANNOT_PRIMARY=7p,$FONT

  RMAX=$(awk '{b=int(($2%180)/10); n[b]++} END{m=0; for(k in n) if(n[k]>m) m=n[k]; print 2*int(m/2)+2}' paxes.txt)
  gmt inset begin -DjTL+w2.9c/3.7c+o0.55c/0.25c -F+gwhite+p0.3p,gray40+c0.1c -M0.25c/0.25c/0.75c/0.4c
    gmt rose paxes.txt -R0/$RMAX/0/360 -JX2.4c -A10 -T -Zu -Gred3 -W0.3p,black -L-,-,-,N \
        -Bxg$((RMAX/2)) -Byg30 --MAP_GRID_PEN_PRIMARY=0.2p,gray60 --MAP_FRAME_PEN=0.3p --FONT_ANNOT_PRIMARY=7p,$FONT
    echo "P axes (n = $N)" | gmt text -R0/1/0/1 -JX2.4c -F+cBC+f7p,$FONT,black -D0/-0.65c -N
  gmt inset end

  gmt basemap -LjBR+o0.4c/0.45c+c40.75+w50k+f+u -F+gwhite+p0.3p,gray40+c0.15c/0.1c \
      --FONT_ANNOT_PRIMARY=7p,$FONT --FONT_LABEL=7p,$FONT
  gmt basemap -TdjTR+w0.9c+l,,,N+o0.45c/0.35c -F+gwhite+p0.3p,gray40+c0.1c --FONT_TITLE=8p,$FONT

  gmt colorbar -Cssz_neutral.cpt -DJBC+w15c/0.3c+o0/2.1c+h+ef -Bxa1000f250+l"Elevation (m)" \
      --MAP_FRAME_PEN=0.5p
gmt end
