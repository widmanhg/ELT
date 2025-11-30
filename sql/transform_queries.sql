-- Transformación de datos RAW a ANALYTICS
INSERT INTO analytics_earthquakes (
    id,
    magnitude,
    magnitude_category,
    place,
    country,
    region,
    time,
    year,
    month,
    day,
    hour,
    day_of_week,
    longitude,
    latitude,
    depth,
    depth_category,
    is_shallow,
    tsunami_risk,
    alert_level,
    significance,
    felt_reports,
    status,
    type
)
SELECT 
    r.id,
    COALESCE(r.magnitude, 0) as magnitude,
    
    -- Categorización de magnitud
    CASE 
        WHEN r.magnitude < 3.0 THEN 'Micro'
        WHEN r.magnitude < 4.0 THEN 'Minor'
        WHEN r.magnitude < 5.0 THEN 'Light'
        WHEN r.magnitude < 6.0 THEN 'Moderate'
        WHEN r.magnitude < 7.0 THEN 'Strong'
        WHEN r.magnitude < 8.0 THEN 'Major'
        ELSE 'Great'
    END as magnitude_category,
    
    r.place,
    
    -- Extraer país del campo 'place'
    CASE 
        WHEN r.place LIKE '%Mexico%' THEN 'Mexico'
        WHEN r.place LIKE '%Indonesia%' THEN 'Indonesia'
        WHEN r.place LIKE '%Japan%' THEN 'Japan'
        WHEN r.place LIKE '%Chile%' THEN 'Chile'
        WHEN r.place LIKE '%Peru%' THEN 'Peru'
        WHEN r.place LIKE '%Philippines%' THEN 'Philippines'
        WHEN r.place LIKE '%Alaska%' THEN 'United States'
        WHEN r.place LIKE '%California%' THEN 'United States'
        WHEN r.place LIKE '%Russia%' THEN 'Russia'
        WHEN r.place LIKE '%Turkey%' THEN 'Turkey'
        WHEN r.place LIKE '%New Zealand%' THEN 'New Zealand'
        WHEN r.place LIKE '%Fiji%' THEN 'Fiji'
        ELSE 'Other'
    END as country,
    
    -- Extraer región
    SUBSTRING(r.place FROM 1 FOR 100) as region,
    
    r.time,
    EXTRACT(YEAR FROM r.time) as year,
    EXTRACT(MONTH FROM r.time) as month,
    EXTRACT(DAY FROM r.time) as day,
    EXTRACT(HOUR FROM r.time) as hour,
    
    -- Día de la semana
    TO_CHAR(r.time, 'Day') as day_of_week,
    
    r.longitude,
    r.latitude,
    COALESCE(r.depth, 0) as depth,
    
    -- Categorización de profundidad
    CASE 
        WHEN r.depth < 70 THEN 'Shallow'
        WHEN r.depth < 300 THEN 'Intermediate'
        ELSE 'Deep'
    END as depth_category,
    
    -- Sismo superficial (más peligroso)
    CASE WHEN r.depth < 70 THEN TRUE ELSE FALSE END as is_shallow,
    
    -- Riesgo de tsunami
    CASE WHEN r.tsunami = 1 THEN TRUE ELSE FALSE END as tsunami_risk,
    
    COALESCE(r.alert, 'none') as alert_level,
    COALESCE(r.sig, 0) as significance,
    COALESCE(r.felt, 0) as felt_reports,
    COALESCE(r.status, 'unknown') as status,
    COALESCE(r.type, 'unknown') as type

FROM raw_data_earthquakes r
WHERE r.magnitude IS NOT NULL
  AND r.time IS NOT NULL
  AND r.longitude IS NOT NULL
  AND r.latitude IS NOT NULL
ON CONFLICT (id) DO NOTHING;