# bimodal-hypocentral-exceedance-operators

*Heaviside exceedance functionals over a depth-bimodal hypocentral ensemble.*

Regime-conditioned spectral kernels are propagated from a moment-homogenised catalogue onto a site-modulated lattice; threshold crossings are accumulated per lithospheric source class and contracted into a normalised partition field.

```
N_k(x) = Σ_i H[ ln Y_i(x) − ln y_k ]
S_k(x) = 100 · N_k⁺(x) / ( N_k⁺(x) + N_k⁻(x) )
```

## Topology

| Stratum | Operators |
|---|---|
| Ingestion | `acquire_hypocentres` · `acquire_tensors` · `homogenise` |
| Bifurcation | `hypocentral` · `bifurcate` · `completeness` |
| Impedance | `site_field` |
| Propagation | `kernel` · `exceedance` · `decay` |
| Contraction | `marshal` · `node_extrema` · `rasterise_exposure` · `exposure` |
| Invariance | `robustness` · `epicentral` |
| Cartography | `render/` |

## Execution

```bash
conda env create -f environment.yml && conda activate bheo
./run.sh            # core
./run.sh render     # cartography
```

`T` (ISO-3166 alpha-2) is required by `fig_domain`. Exposure operators expect `data/adm1_*.geojson` and `data/adm1_*.gmt`.

## Upstream

ISC Bulletin (10.31905/D808B830) · ISC-GEM (10.31905/D808B825) · ANSS ComCat (10.5066/F7MS3QZH) · Global CMT · Slab2 (10.5066/F7PV6JNV) · CRUST1.0 · SRTM15+ · USGS Vs30 · GEM Global Active Faults · GHS-POP R2023A (10.2905/2FF68A52-5B5B-4A22-8F40-C41DA8332CFE) · geoBoundaries gbOpen · cpt-city

Derived tables in `data/` remain subject to upstream terms.

## Citation

`CITATION.cff` · DOI: 10.5281/zenodo.25274610

## Licence

MIT (code)
