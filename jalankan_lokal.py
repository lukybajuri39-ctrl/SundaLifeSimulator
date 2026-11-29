# Menjalankan versi browser di komputer sendiri.
#   Mac / Linux:  python3 jalankan_lokal.py
#   Windows:      py jalankan_lokal.py
# Lalu buka http://localhost:8080 di Chrome / Safari / Firefox.
# Dari iPhone / iPad / HP di Wi-Fi yang sama: http://IP-komputer:8080
import gzip, os, sys
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler

os.chdir(os.path.dirname(os.path.abspath(__file__)))
_cache = {}

def gz(path):
    st = os.stat(path)
    key = (path, st.st_mtime)
    if key not in _cache:
        with open(path, "rb") as f:
            _cache[key] = gzip.compress(f.read(), 6)
    return _cache[key]

class H(SimpleHTTPRequestHandler):
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, ".wasm": "application/wasm", ".js": "text/javascript", ".pck": "application/octet-stream"}
    protocol_version = "HTTP/1.1"

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def do_GET(self):
        path = self.translate_path(self.path.split("?")[0])
        ae = self.headers.get("Accept-Encoding", "")
        if "gzip" in ae and os.path.isfile(path) and path.endswith((".wasm", ".js", ".pck", ".html")):
            data = gz(path)
            self.send_response(200)
            self.send_header("Content-Type", self.guess_type(path))
            self.send_header("Content-Encoding", "gzip")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        super().do_GET()

    def log_message(self, *a):
        pass

if __name__ == "__main__":
    ThreadingHTTPServer.daemon_threads = True
    srv = ThreadingHTTPServer(("", 8080), H)
    print("Server jalan. Buka http://localhost:8080/index.html  (Ctrl+C untuk berhenti)")
    print("Muat pertama bisa 10-30 detik karena dunia game dibangun. Mohon tunggu.")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
