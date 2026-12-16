#!/usr/bin/env bash
# exposure
set -e
R=69.5/74/39.5/42
J=L71.75/40.75/39/42/9c
FONT=NimbusSans-Regular
mkdir -p ~/.gmt
grep -qs NimbusSans-Regular ~/.gmt/PSL_custom_fonts.txt || \
  printf "NimbusSans-Regular\t0.729\t0\nNimbusSans-Italic\t0.729\t0\nNimbusSans-Bold\t0.729\t0\n" >> ~/.gmt/PSL_custom_fonts.txt
gmt set FONT_ANNOT_PRIMARY 7p,$FONT FONT_LABEL 7p,$FONT FONT_TAG 8p,$FONT MAP_FRAME_TYPE plain \
        MAP_FRAME_PEN 0.6p MAP_TICK_PEN_PRIMARY 0.5p MAP_GRID_PEN_PRIMARY 0.2p,gray60 \
        MAP_ANNOT_OBLIQUE lat_horizontal FORMAT_GEO_MAP ddd.xF MAP_TICK_LENGTH_PRIMARY 0.1c

gmt grdconvert pop_30s.tif -Gpop.nc
gmt grdmath pop.nc Y COSD 0.858684 MUL DIV = dens.nc
gmt grdmath dens.nc 1 LT NaN dens.nc 1 MAX LOG10 IFELSE = ldens.nc
gmt makecpt -CSCM/lapaz -I -T0/4/0.05 -Z > dens.cpt
printf "0 a 1\n1 a 10\n2 a 100\n3 a 1000\n4 a 10@+4@+\n" > cbticks.txt

for c in 3 4; do
  awk -v c=$c '{print $1, $2, $c}' counts.xyz | gmt xyz2grd -R$R -I0.05 -r -fg -Gn_$c.nc
  gmt grdfilter n_$c.nc -Fg20 -D2 -Gnf_$c.nc
  gmt grdsample nf_$c.nc -I0.01 -nc -Gns_$c.nc
done

gmt begin fig_population_exposure png,pdf
  gmt basemap -R$R -J$J -Bxa1f0.5g0.5 -Bya0.5f0.25g0.5 -BWSne
  gmt grdimage ldens.nc -Cdens.cpt -Q
  gmt basemap -Bxg0.5 -Byg0.5 -B+n
  for c in adm1_*.gmt; do gmt plot "$c" -W0.25p,gray45; done
  gmt coast -N1/0.6p,gray15 -Df
  gmt grdcontour ns_4.nc -C+0.75 -W0.8p,darkorange2,4_2:0 -Q30
  gmt grdcontour ns_3.nc -C+0.75 -W0.8p,firebrick3 -Q30
  cat > cities.txt << 'EOF'
71.67 41.00 N1
72.34 40.78 N2
71.79 40.39 N3
70.94 40.53 N4
71.72 40.47 N5
EOF
  gmt plot cities.txt -Sc0.12c -Gwhite -W0.4p,black
  awk '{print $1, $2, $3}' cities.txt | awk '{
    if ($3=="N1") j="BC 0/0.12c"; else if ($3=="N2") j="LM 0.12c/0";
    else if ($3=="N3") j="TC 0/-0.12c"; else if ($3=="N4") j="RM -0.12c/0"; else j="LM 0.12c/0";
    split(j, a, " "); print $1, $2, a[1], a[2], $3}' > clab.txt
  while read lo la jj off nm; do
    echo "$lo $la $nm" | gmt text -F+f6.5p,$FONT,black+j$jj -D$off
  done < clab.txt
  echo "71.50 40.70 Basin" | gmt text -F+f7p,$FONT,black+jCM
  echo "a)" | gmt text -F+cTL+f8p,$FONT,black+jBL -D0/0.15c -N
  gmt colorbar -Cdens.cpt -Dx4.5c/-0.8c+w8c/0.25c+h+jTC+ef -Bxccbticks.txt -Bxf0.5 \
      -Bx+l"Population density (persons km@+-2@+), GHSL R2023A, 2020"

  cat > prov.txt << 'EOF'
1 3.84 1.09 3.84 N3
2 3.12 2.19 3.11 N2
3 2.77 2.72 2.58 N1
4 1.56 0.57 1.29 N7
5 1.36 0.61 1.35 N22
6 1.23 0.80 0.53 N23
7 0.64 0.10 0.35 N9
8 0.45 0.11 0.45 N24
EOF
  awk '{print $1, "a", $5}' prov.txt > yann.txt
  gmt basemap -R0/4.2/0.4/8.6 -JX5.4c/-5.6c -X10.6c -Bxa1f0.5g1+l"Population (millions)" -Byc"yann.txt" -BWSne \
      --MAP_GRID_PEN_PRIMARY=0.2p,gray75
  awk '{print $2, $1-0.27}' prov.txt | gmt plot -SB0.25u+b0 -Ggray80 -W0.25p,gray30
  awk '{print $3, $1}'      prov.txt | gmt plot -SB0.25u+b0 -Gfirebrick3 -W0.25p,gray30
  awk '{print $4, $1+0.27}' prov.txt | gmt plot -SB0.25u+b0 -Gdarkorange2 -W0.25p,gray30
  cat > leg.txt << 'EOF'
S 0.2c r 0.3c gray80 0.25p,gray30 0.45c Total in window
S 0.2c r 0.3c firebrick3 0.25p,gray30 0.45c Shallow, PGA @~\263@~ 0.1 g
S 0.2c r 0.3c darkorange2 0.25p,gray30 0.45c Intermediate-depth, PGA @~\263@~ 0.02 g
EOF
  gmt legend leg.txt -DjBR+w4.1c+o0.08c/0.08c -F+gwhite --FONT_ANNOT_PRIMARY=6p,$FONT
  echo "b)" | gmt text -F+cTL+f8p,$FONT,black+jBL -D0/0.15c -N
gmt end
