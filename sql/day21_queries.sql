-- Day 21: first spatial queries on Nanumba South (PostGIS)

\echo '1. Tables in the database'
\dt

\echo '2. District area in km2, computed by PostGIS'
SELECT round((ST_Area(geom) / 1e6)::numeric, 2) AS area_km2
FROM boundary;

\echo '3. Number of grid cells'
SELECT count(*) AS cells
FROM grid;

\echo '4. The five greenest cells'
SELECT cell_id, round(value_mean::numeric, 3) AS ndvi_mean
FROM grid
WHERE value_mean IS NOT NULL
ORDER BY value_mean DESC
LIMIT 5;

\echo '5. Cells within 10 km of the greenest cell'
WITH greenest AS (
    SELECT geom
    FROM grid
    WHERE value_mean IS NOT NULL
    ORDER BY value_mean DESC
    LIMIT 1
)
SELECT count(*) AS cells_within_10km,
       round(avg(g.value_mean)::numeric, 3) AS mean_ndvi
FROM grid AS g, greenest
WHERE ST_DWithin(g.geom, greenest.geom, 10000);

\echo '6. Centre of the greenest cell in latitude and longitude'
SELECT cell_id,
       round(ST_Y(ST_Transform(ST_Centroid(geom), 4326))::numeric, 5) AS lat,
       round(ST_X(ST_Transform(ST_Centroid(geom), 4326))::numeric, 5) AS lon
FROM grid
WHERE value_mean IS NOT NULL
ORDER BY value_mean DESC
LIMIT 1;

\echo '7. Number of cells per NDVI class'
SELECT CASE
           WHEN value_mean < 0.2 THEN '1 low (< 0.2)'
           WHEN value_mean < 0.4 THEN '2 medium (0.2-0.4)'
           ELSE '3 high (>= 0.4)'
       END AS ndvi_class,
       count(*) AS cells
FROM grid
WHERE value_mean IS NOT NULL
GROUP BY ndvi_class
ORDER BY ndvi_class;
