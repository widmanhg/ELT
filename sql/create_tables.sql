-- Tabla RAW (datos sin modificar)
CREATE TABLE IF NOT EXISTS raw_data_earthquakes (
    id VARCHAR(50) PRIMARY KEY,
    magnitude FLOAT,
    place TEXT,
    time TIMESTAMP,
    updated TIMESTAMP,
    timezone INT,
    url TEXT,
    detail TEXT,
    felt INT,
    cdi FLOAT,
    mmi FLOAT,
    alert VARCHAR(20),
    status VARCHAR(20),
    tsunami INT,
    sig INT,
    net VARCHAR(10),
    code VARCHAR(50),
    ids TEXT,
    sources TEXT,
    types TEXT,
    nst INT,
    dmin FLOAT,
    rms FLOAT,
    gap FLOAT,
    "magType" VARCHAR(10),
    type VARCHAR(50),
    title TEXT,
    longitude FLOAT,
    latitude FLOAT,
    depth FLOAT,
    loaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabla ANALYTICS (datos transformados)
CREATE TABLE IF NOT EXISTS analytics_earthquakes (
    id VARCHAR(50) PRIMARY KEY,
    magnitude FLOAT NOT NULL,
    magnitude_category VARCHAR(20),
    place TEXT,
    country VARCHAR(100),
    region VARCHAR(100),
    time TIMESTAMP NOT NULL,
    year INT,
    month INT,
    day INT,
    hour INT,
    day_of_week VARCHAR(10),
    longitude FLOAT NOT NULL,
    latitude FLOAT NOT NULL,
    depth FLOAT,
    depth_category VARCHAR(20),
    is_shallow BOOLEAN,
    tsunami_risk BOOLEAN,
    alert_level VARCHAR(20),
    significance INT,
    felt_reports INT,
    status VARCHAR(20),
    type VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Índices para mejorar performance
CREATE INDEX IF NOT EXISTS idx_analytics_magnitude ON analytics_earthquakes(magnitude);
CREATE INDEX IF NOT EXISTS idx_analytics_time ON analytics_earthquakes(time);
CREATE INDEX IF NOT EXISTS idx_analytics_location ON analytics_earthquakes(latitude, longitude);
CREATE INDEX IF NOT EXISTS idx_analytics_country ON analytics_earthquakes(country);
CREATE INDEX IF NOT EXISTS idx_raw_time ON raw_data_earthquakes(time);