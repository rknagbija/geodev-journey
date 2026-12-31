-- Day 23: buildings from OpenStreetMap

\echo '1. Buildings in the district, by category'
SELECT building, count(*) AS buildings
FROM osm_buildings
GROUP BY building
ORDER BY buildings DESC;

\echo '2. Buildings within 500 m, 1 km and 2 km of each town'
SELECT p.name,
       count(*) FILTER (WHERE ST_DWithin(b.geometry, ST_Centroid(p.geometry), 500)) AS within_500m,
       count(*) FILTER (WHERE ST_DWithin(b.geometry, ST_Centroid(p.geometry), 1000)) AS within_1km,
       count(*) AS within_2km
FROM osm_places AS p
JOIN osm_buildings AS b ON ST_DWithin(b.geometry, ST_Centroid(p.geometry), 2000)
WHERE p.place = 'town'
GROUP BY p.name
ORDER BY within_2km DESC;

\echo '3. The ten grid cells with the most buildings, and their NDVI'
SELECT g.cell_id, count(b.*) AS buildings, round(g.value_mean::numeric, 3) AS ndvi
FROM grid AS g
JOIN osm_buildings AS b ON ST_Intersects(ST_Centroid(b.geometry), g.geom)
GROUP BY g.cell_id, g.value_mean
ORDER BY buildings DESC
LIMIT 10;

\echo '4. Built-up area per town (total building footprint within 1 km, m2)'
SELECT p.name, round(sum(b.area_m2)) AS footprint_m2
FROM osm_places AS p
JOIN osm_buildings AS b ON ST_DWithin(b.geometry, ST_Centroid(p.geometry), 1000)
WHERE p.place = 'town'
GROUP BY p.name
ORDER BY footprint_m2 DESC;

\echo '5. Building categories within 1 km of each town'
SELECT p.name, b.building, count(*) AS buildings
FROM osm_places AS p
JOIN osm_buildings AS b ON ST_DWithin(b.geometry, ST_Centroid(p.geometry), 1000)
WHERE p.place = 'town'
GROUP BY p.name, b.building
ORDER BY p.name, buildings DESC;
