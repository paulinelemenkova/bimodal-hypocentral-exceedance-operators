#!/usr/bin/env bash
# orchestration
set -e
cd "$(dirname "$0")/data"
C=../core
if [ "$1" = render ]; then
  for f in ../render/*.py; do python3 "$f"; done
  for f in ../render/*.sh; do
    case $f in
      *fig_domain.sh) [ -n "$T" ] || continue ;;
      *fig_population_exposure.sh) [ -s pop_30s.tif ] || continue ;;
    esac
    bash "$f"
  done
  exit
fi
[ -s hypocentres.csv ] || { python3 $C/acquire_hypocentres.py raw; python3 $C/homogenise.py raw; }
[ -s gcmt.csv ] || python3 $C/acquire_tensors.py gcmt.csv
[ -s vs30_nodes.xyz ] || bash $C/site_field.sh
python3 $C/bifurcate.py hypocentres.csv slab_a.grd slab_b.grd
python3 $C/completeness.py hypocentres_pop.csv mc_periods.csv
python3 $C/exceedance.py vs30_nodes.xyz hypocentres_pop.csv gcmt.csv
python3 $C/marshal.py vs30_nodes.xyz
python3 $C/node_extrema.py
python3 $C/robustness.py vs30_nodes.xyz hypocentres_pop.csv
python3 $C/epicentral.py vs30_nodes.xyz hypocentres_pop.csv
python3 $C/decay.py
if ls adm1_*.geojson >/dev/null 2>&1; then
  python3 $C/rasterise_exposure.py
  python3 $C/exposure.py
fi
