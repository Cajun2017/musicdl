"""Local desktop panel for a musicdl installation.

Serves a small web UI on localhost that shows the installed musicdl
version and plays audio files that already exist in the local library
folders (``musicdl_outputs`` by default). It uses only the Python
standard library, so it runs anywhere musicdl itself runs:

    python panel/app.py            # http://127.0.0.1:8765
    python panel/app.py --port 9000 --library /path/to/music
"""

import argparse
import json
import mimetypes
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

AUDIO_EXTENSIONS = {".mp3", ".flac", ".wav", ".m4a", ".ogg", ".aac", ".opus"}
DEFAULT_LIBRARY_DIRS = ("musicdl_outputs", "downloads")
PANEL_DIR = Path(__file__).resolve().parent


def musicdl_version() -> str:
    try:
        import musicdl

        return musicdl.__version__
    except Exception:
        return "unknown"


def list_library(library_dirs) -> list:
    """List local audio files in the given folders (non-recursive)."""
    items = []
    for folder in library_dirs:
        folder = Path(folder)
        if not folder.is_dir():
            continue
        for path in sorted(folder.iterdir()):
            if path.is_file() and path.suffix.lower() in AUDIO_EXTENSIONS:
                items.append(
                    {
                        "name": path.name,
                        "folder": str(folder),
                        "size_bytes": path.stat().st_size,
                        "url": "/media/" + path.name,
                    }
                )
    return items


def resolve_media_file(library_dirs, name: str):
    """Return the library file for ``name`` or None; blocks path traversal."""
    safe_name = Path(unquote(name)).name
    if Path(safe_name).suffix.lower() not in AUDIO_EXTENSIONS:
        return None
    for folder in library_dirs:
        candidate = Path(folder) / safe_name
        if candidate.is_file():
            return candidate
    return None


def make_handler(library_dirs):
    class PanelHandler(BaseHTTPRequestHandler):
        def log_message(self, *args):  # keep the console quiet
            pass

        def _send_json(self, payload, status=200):
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            path = urlparse(self.path).path
            if path in ("/", "/index.html"):
                body = (PANEL_DIR / "index.html").read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            elif path == "/api/status":
                self._send_json(
                    {
                        "app": "musicdl-panel",
                        "musicdl_version": musicdl_version(),
                        "library_dirs": [str(d) for d in library_dirs],
                        "track_count": len(list_library(library_dirs)),
                    }
                )
            elif path == "/api/library":
                self._send_json({"tracks": list_library(library_dirs)})
            elif path.startswith("/media/"):
                media = resolve_media_file(library_dirs, path[len("/media/"):])
                if media is None:
                    self._send_json({"error": "not found"}, status=404)
                    return
                body = media.read_bytes()
                content_type = mimetypes.guess_type(media.name)[0] or "audio/mpeg"
                self.send_response(200)
                self.send_header("Content-Type", content_type)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            else:
                self._send_json({"error": "not found"}, status=404)

    return PanelHandler


def main():
    parser = argparse.ArgumentParser(description="musicdl local desktop panel")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument(
        "--library",
        action="append",
        help="Local music folder to show (repeatable). "
        "Defaults to musicdl_outputs and downloads.",
    )
    args = parser.parse_args()
    library_dirs = args.library or list(DEFAULT_LIBRARY_DIRS)
    server = ThreadingHTTPServer((args.host, args.port), make_handler(library_dirs))
    print(f"musicdl panel: http://{args.host}:{args.port} (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
