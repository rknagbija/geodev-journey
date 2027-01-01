# Portfolio project: planting advisory map for Nanumba South

## Goal
A phone-friendly map for farmers in Nanumba South (Northern Ghana). The district is divided
into zones; tapping a zone shows the recommended planting window for a crop, based on
12 seasons of data (2015–2026), with how reliable that advice has been.

## Decisions
- First crop: **maize**. Its planting is tied directly to the rains settling, which satellite
  rainfall data can measure. Yam (planted earlier, in mounds) follows as version 2.
- Users: farmers with smartphones, through a mobile-friendly web map (no app to install).
- Language: English first; Likpakpaln later.
- Zones: 5 km grid, matching the CHIRPS rainfall pixel size (about 5.5 km).
- The app gives advice, not guarantees: every recommendation shows how reliable it was in past years.

## Data
| Need | Source |
|---|---|
| Daily rainfall, 2015–2026 | CHIRPS v3 Final |
| Recent rainfall for alerts | CHIRPS v3 Preliminary (every 5 days) |
| Vegetation | Sentinel-2 NDVI (consistent from 2017) |
| Soil | iSDAsoil (30 m) |
| Crop requirements | FAO, Ministry of Food and Agriculture (MoFA) |

## Phases
1. **Data:** load CHIRPS daily rainfall per zone into PostGIS
2. **Onset:** find the start of the rains per zone and year
3. **Advice:** recommended maize planting window per zone, with reliability
4. **API:** FastAPI endpoints, e.g. `/zones/43/maize`
5. **Map:** phone-friendly MapLibre map: tap a zone, see the advice
6. **Later:** soil and NDVI, rain-onset alerts, yam, Likpakpaln, feedback from farmers and MoFA extension officers

## Validation
Local knowledge confirmed the core assumption: around Lungni, maize is sown when the rains
settle, while yams are planted earlier. Onset rules will be checked against farmers' experience.
