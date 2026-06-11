-- Enable PostGIS
CREATE EXTENSION IF NOT EXISTS postgis;

-- Trauma Centers
CREATE TABLE trauma_centers (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    address TEXT,
    city VARCHAR(100),
    country VARCHAR(50),
    phone VARCHAR(50),
    capacity INT,
    level VARCHAR(10), -- I, II, III
    geom GEOMETRY(Point, 4326),
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_trauma_geom ON trauma_centers USING GIST(geom);

-- Ambulances
CREATE TABLE ambulances (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255),
    provider VARCHAR(100),
    phone VARCHAR(50),
    available BOOLEAN DEFAULT TRUE,
    current_lat DOUBLE PRECISION,
    current_lon DOUBLE PRECISION,
    geom GEOMETRY(Point, 4326),
    last_updated TIMESTAMP DEFAULT NOW()
);

-- Police Stations
CREATE TABLE police_stations (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255),
    address TEXT,
    phone VARCHAR(50),
    jurisdiction VARCHAR(100),
    geom GEOMETRY(Point, 4326)
);

-- Rescue Services (Towing)
CREATE TABLE rescue_services (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255),
    type VARCHAR(50), -- towing, roadside, heavy
    phone VARCHAR(50),
    operating_hours VARCHAR(100),
    geom GEOMETRY(Point, 4326)
);

-- Incidents Log
CREATE TABLE incidents (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR(100),
    latitude DOUBLE PRECISION,
    longitude DOUBLE PRECISION,
    severity_score DOUBLE PRECISION,
    message TEXT,
    geom GEOMETRY(Point, 4326),
    created_at TIMESTAMP DEFAULT NOW(),
    resolved BOOLEAN DEFAULT FALSE
);

-- Create spatial index on incidents
CREATE INDEX idx_incidents_geom ON incidents USING GIST(geom);