"""Exercise the three command-line tools with a loopback HTTP API."""
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from subprocess import run
from threading import Thread

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "demo_output"


class SampleAPI(BaseHTTPRequestHandler):
    def do_GET(self):
        endpoints = {"/books": "books.json", "/scores": "scores.json"}
        if self.path not in endpoints:
            self.send_error(404)
            return
        body = (ROOT / "sample" / endpoints[self.path]).read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


def run_demo():
    OUTPUT.mkdir(exist_ok=True)
    with HTTPServer(("127.0.0.1", 0), SampleAPI) as server:
        base = f"http://127.0.0.1:{server.server_port}"
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            for script, arg in [("books.py", base + "/books"),
                                ("scores.py", base + "/scores"),
                                ("users.py", ROOT / "sample/users.csv")]:
                run([sys.executable, ROOT / script, arg], cwd=OUTPUT, check=True)
        finally:
            server.shutdown()
            thread.join()
    print("Results are in demo_output/")


if __name__ == "__main__":
    run_demo()
