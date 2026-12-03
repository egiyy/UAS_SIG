"""
Server Lokal Sederhana untuk WebGIS Kelompok IK-09.
Menggunakan Python standar (http.server + sqlite3) tanpa perlu install library tambahan.
Database SQLite (ik09_longsor.db) otomatis dibuat dari file SQL di ../05_SQL_DATABASE/.
"""
import json
import sqlite3
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

WEB_DIR = Path(__file__).resolve().parent
SQL_DIR = WEB_DIR.parent / "05_SQL_DATABASE"
DB_PATH = WEB_DIR / "ik09_longsor.db"


def init_database(force_reset=False):
    if force_reset and DB_PATH.exists():
        DB_PATH.unlink()
    if DB_PATH.exists():
        return
    conn = sqlite3.connect(DB_PATH)
    conn.executescript((SQL_DIR / "schema_sqlite.sql").read_text(encoding="utf-8"))
    conn.executescript((SQL_DIR / "seed_kecamatan_sqlite.sql").read_text(encoding="utf-8"))
    conn.executescript((SQL_DIR / "seed_titik_longsor.sql").read_text(encoding="utf-8"))
    conn.commit()
    conn.close()
    print(f"[DB] Database SQLite siap di: {DB_PATH}")


class IK09Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(WEB_DIR), **kwargs)

    def send_json(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def read_json_body(self):
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length).decode("utf-8") if length > 0 else "{}"
        return json.loads(raw)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/api/kecamatan":
            conn = sqlite3.connect(DB_PATH)
            rows = conn.execute("SELECT geojson FROM kecamatan ORDER BY kecamatan").fetchall()
            conn.close()
            features = [json.loads(r[0]) for r in rows]
            return self.send_json(200, {"type": "FeatureCollection", "features": features})

        if parsed.path == "/api/longsor":
            conn = sqlite3.connect(DB_PATH)
            conn.row_factory = sqlite3.Row
            rows = conn.execute("SELECT * FROM titik_longsor ORDER BY tahun DESC, tanggal DESC").fetchall()
            conn.close()
            return self.send_json(200, [dict(r) for r in rows])

        return super().do_GET()

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path == "/api/longsor":
            data = self.read_json_body()
            conn = sqlite3.connect(DB_PATH)
            # Generate ID baru jika belum dikirim
            new_id = data.get("id")
            if not new_id:
                cnt = conn.execute("SELECT COUNT(*) FROM titik_longsor").fetchone()[0] + 1
                new_id = f"LB-{data.get('tahun', 2023)}-WEB{cnt:02d}"
            conn.execute(
                """INSERT INTO titik_longsor
                   (id, tanggal, tahun, kecamatan, pekon, lokasi, jenis, dampak, rumah_terd, ketelitian, sumber_url, lat, lon)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    new_id,
                    data["tanggal"],
                    int(data["tahun"]),
                    data["kecamatan"],
                    data["pekon"],
                    data["lokasi"],
                    data.get("jenis", "Tanah longsor"),
                    data["dampak"],
                    int(data.get("rumah_terd", 0)),
                    data.get("ketelitian", "Input melalui WebGIS"),
                    data.get("sumber_url", ""),
                    float(data["lat"]),
                    float(data["lon"]),
                ),
            )
            conn.commit()
            conn.row_factory = sqlite3.Row
            row = dict(conn.execute("SELECT * FROM titik_longsor WHERE id = ?", (new_id,)).fetchone())
            conn.close()
            return self.send_json(201, row)

        if parsed.path == "/api/reset":
            init_database(force_reset=True)
            return self.send_json(200, {"ok": True, "message": "Database direset ke 18 data awal."})

        return self.send_json(404, {"error": "Endpoint tidak ditemukan"})

    def do_PUT(self):
        parsed = urlparse(self.path)
        if parsed.path.startswith("/api/longsor/"):
            item_id = parsed.path.split("/")[-1]
            data = self.read_json_body()
            conn = sqlite3.connect(DB_PATH)
            cur = conn.execute(
                """UPDATE titik_longsor
                   SET tanggal=?, tahun=?, kecamatan=?, pekon=?, lokasi=?, dampak=?, rumah_terd=?, sumber_url=?, lat=?, lon=?
                   WHERE id=?""",
                (
                    data["tanggal"],
                    int(data["tahun"]),
                    data["kecamatan"],
                    data["pekon"],
                    data["lokasi"],
                    data["dampak"],
                    int(data.get("rumah_terd", 0)),
                    data.get("sumber_url", ""),
                    float(data["lat"]),
                    float(data["lon"]),
                    item_id,
                ),
            )
            conn.commit()
            if cur.rowcount == 0:
                conn.close()
                return self.send_json(404, {"error": "Data tidak ditemukan"})
            conn.row_factory = sqlite3.Row
            row = dict(conn.execute("SELECT * FROM titik_longsor WHERE id = ?", (item_id,)).fetchone())
            conn.close()
            return self.send_json(200, row)
        return self.send_json(404, {"error": "Endpoint tidak ditemukan"})

    def do_DELETE(self):
        parsed = urlparse(self.path)
        if parsed.path.startswith("/api/longsor/"):
            item_id = parsed.path.split("/")[-1]
            conn = sqlite3.connect(DB_PATH)
            cur = conn.execute("DELETE FROM titik_longsor WHERE id = ?", (item_id,))
            conn.commit()
            conn.close()
            if cur.rowcount == 0:
                return self.send_json(404, {"error": "Data tidak ditemukan"})
            return self.send_json(200, {"deleted": item_id})
        return self.send_json(404, {"error": "Endpoint tidak ditemukan"})


if __name__ == "__main__":
    import sys
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8090
    init_database()
    print(f"[SERVER] WebGIS IK-09 berjalan di http://localhost:{port}")
    ThreadingHTTPServer(("127.0.0.1", port), IK09Handler).serve_forever()
