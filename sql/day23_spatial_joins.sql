-- Day 23: spatial joins between OpenStreetMap data and the NDVI grid

\echo '1. Places in OpenStreetMap by type'
SELECT place, count(*) AS places
FROM osm_places
GROUP BY place
ORDER BY places DESC;

\echo '2. Towns and the NDVI of the grid cell they lie in (spatial join)'
SELECT p.name, p.place, g.cell_id, round(g.value_mean::numeric, 3) AS ndvi
FROM osm_places AS p
JOIN grid AS g ON ST_Intersects(p.geometry, g.geom)
WHERE p.place IN ('city', 'town')
ORDER BY p.name;

\echo '3. Places in the five greenest and five driest cells'
(SELECT 'greenest' AS cells, g.cell_id, round(g.value_mean::numeric, 3) AS ndvi, p.name
 FROM grid AS g
 LEFT JOIN osm_places AS p ON ST_Intersects(p.geometry, g.geom)
 WHERE g.cell_id IN (SELECT cell_id FROM grid ORDER BY value_mean DESC LIMIT 5))
UNION ALL
(SELECT 'driest', g.cell_id, round(g.value_mean::numeric, 3), p.name
 FROM grid AS g
 LEFT JOIN osm_places AS p ON ST_Intersects(p.geometry, g.geom)
 WHERE g.cell_id IN (SELECT cell_id FROM grid ORDER BY value_mean ASC LIMIT 5))
ORDER BY cells, ndvi DESC;

\echo '4. Road length inside the district, by road type (km)'
SELECT r.highway,
       round((sum(ST_Length(ST_Intersection(r.geometry, b.geom))) / 1000)::numeric, 1) AS km
FROM osm_roads AS r
JOIN boundary AS b ON ST_Intersects(r.geometry, b.geom)
GROUP BY r.highway
ORDER BY km DESC;

\echo '5. NDVI of cells crossed by a main road vs other cells'
SELECT CASE
           WHEN EXISTS (
               SELECT 1 FROM osm_roads AS r
               WHERE r.highway IN ('trunk', 'primary', 'secondary')
                 AND ST_Intersects(r.geometry, g.geom)
           ) THEN 'crossed by a main road'
           ELSE 'no main road'
       END AS cell_type,
       count(*) AS cells,
       round(avg(g.value_mean)::numeric, 3) AS mean_ndvi
FROM grid AS g
GROUP BY cell_type;

\echo '6. Water features in the greenest cell (cell 66)'
SELECT DISTINCT w.name, w.waterway, w."natural"
FROM osm_water AS w
JOIN grid AS g ON ST_Intersects(w.geometry, g.geom)
WHERE g.cell_id = 66;
