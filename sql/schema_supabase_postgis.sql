-- ============================================================
-- Skema Database WebGIS Kelompok IK-09 (PostgreSQL + PostGIS / Supabase)
-- Tema: Pemetaan Zonasi Kerentanan Tanah Longsor Kab. Lampung Barat
-- ============================================================

CREATE EXTENSION IF NOT EXISTS postgis;

-- 1. Tabel Batas & Statistik 15 Kecamatan
DROP TABLE IF EXISTS kecamatan CASCADE;
CREATE TABLE kecamatan (
    kode_kec TEXT PRIMARY KEY,
    kecamatan TEXT NOT NULL,
    luas_km2 NUMERIC(10, 2),
    pddk_2021 INTEGER,
    pddk_2023 INTEGER,
    kepad_2023 NUMERIC(10, 2),
    ch_2021 NUMERIC(10, 1),
    ch_2022 NUMERIC(10, 1),
    ch_2023 NUMERIC(10, 1),
    ch_mean NUMERIC(10, 1),
    idx_ker NUMERIC(6, 3),
    kls_ker TEXT,
    geojson JSONB,
    geom GEOMETRY(MultiPolygon, 4326)
);

-- 2. Tabel Titik Kejadian Tanah Longsor (Dinamis: Tambah / Ubah / Hapus via Web)
DROP TABLE IF EXISTS titik_longsor CASCADE;
CREATE TABLE titik_longsor (
    id TEXT PRIMARY KEY,
    tanggal TEXT NOT NULL,
    tahun INTEGER NOT NULL,
    kecamatan TEXT NOT NULL,
    pekon TEXT NOT NULL,
    lokasi TEXT NOT NULL,
    jenis TEXT DEFAULT 'Tanah longsor',
    dampak TEXT NOT NULL,
    rumah_terd INTEGER DEFAULT 0,
    ketelitian TEXT DEFAULT 'Input melalui WebGIS',
    sumber_url TEXT,
    lat DOUBLE PRECISION NOT NULL,
    lon DOUBLE PRECISION NOT NULL,
    geom GEOMETRY(Point, 4326),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Trigger otomatis mengisi kolom geom PostGIS dari lat/lon saat INSERT/UPDATE
CREATE OR REPLACE FUNCTION set_longsor_geom()
RETURNS TRIGGER AS $$
BEGIN
    NEW.geom := ST_SetSRID(ST_MakePoint(NEW.lon, NEW.lat), 4326);
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_set_longsor_geom
BEFORE INSERT OR UPDATE ON titik_longsor
FOR EACH ROW EXECUTE FUNCTION set_longsor_geom();

-- Aktifkan RLS & izinkan akses API publik untuk operasi WebGIS (SELECT, INSERT, UPDATE, DELETE)
ALTER TABLE kecamatan ENABLE ROW LEVEL SECURITY;
ALTER TABLE titik_longsor ENABLE ROW LEVEL SECURITY;

GRANT USAGE ON SCHEMA public TO anon, authenticated;
GRANT SELECT ON kecamatan TO anon, authenticated;
GRANT SELECT, INSERT, UPDATE, DELETE ON titik_longsor TO anon, authenticated;

CREATE POLICY "Public read kecamatan" ON kecamatan FOR SELECT USING (true);
CREATE POLICY "Public read longsor" ON titik_longsor FOR SELECT USING (true);
CREATE POLICY "Public insert longsor" ON titik_longsor FOR INSERT WITH CHECK (true);
CREATE POLICY "Public update longsor" ON titik_longsor FOR UPDATE USING (true);
CREATE POLICY "Public delete longsor" ON titik_longsor FOR DELETE USING (true);

-- Contoh Fungsi Query Spasial PostGIS: Hitung jumlah longsor per kecamatan (Point-in-Polygon)
CREATE OR REPLACE FUNCTION hitung_longsor_per_kecamatan()
RETURNS TABLE(kecamatan TEXT, jumlah_kejadian BIGINT, total_rumah_terdampak BIGINT) AS $$
    SELECT k.kecamatan,
           COUNT(t.id) AS jumlah_kejadian,
           COALESCE(SUM(t.rumah_terd), 0) AS total_rumah_terdampak
    FROM kecamatan k
    LEFT JOIN titik_longsor t ON ST_Within(t.geom, k.geom)
    GROUP BY k.kecamatan
    ORDER BY jumlah_kejadian DESC;
$$ LANGUAGE sql STABLE;
