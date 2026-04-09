import json
import threading
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from core.assistant import Assistant
from services.logger import get_logger
from voice.stt import listen

logger = get_logger(__name__)


class FridayBrowserUI:
    def __init__(self, host: str = "127.0.0.1", port: int = 8765):
        self.host = host
        self.port = port
        self.static_dir = Path(__file__).resolve().parent / "static"

        self.assistant = Assistant()

        self.state_lock = threading.Lock()
        self.running = False
        self.status_text = "Idle"
        self.is_listening = False
        self.messages = []
        self.next_message_id = 1
        self.loop_id = 0
        self.worker_thread = None
        self.server = None

    def _set_status(self, message: str, listening: bool):
        with self.state_lock:
            self.status_text = message
            self.is_listening = listening

    def _append_message(self, role: str, text: str):
        with self.state_lock:
            self.messages.append(
                {"id": self.next_message_id, "role": role, "text": text}
            )
            self.next_message_id += 1

    def _snapshot_state(self):
        with self.state_lock:
            return {
                "status": self.status_text,
                "is_listening": self.is_listening,
                "running": self.running,
                "messages": [dict(message) for message in self.messages],
            }

    def _is_loop_active(self, loop_id: int) -> bool:
        with self.state_lock:
            return self.running and self.loop_id == loop_id

    def _finish_loop(self, loop_id: int) -> bool:
        with self.state_lock:
            if self.loop_id != loop_id:
                return False

            self.running = False
            self.status_text = "Stopped"
            self.is_listening = False
            return True

    def _assistant_loop(self, loop_id: int):
        logger.info("Browser UI listening loop started")
        self._set_status("Listening...", True)

        while self._is_loop_active(loop_id):
            self._set_status("Listening...", True)
            query = listen()

            if not self._is_loop_active(loop_id):
                break

            if not query:
                self._set_status("No speech detected, retrying...", False)
                self._append_message("user", "[no speech detected]")
                continue

            self._append_message("user", query)
            lowered = query.lower()
            if "exit" in lowered or "quit" in lowered:
                self._append_message("assistant", "Session closed.")
                with self.state_lock:
                    if self.loop_id == loop_id:
                        self.running = False
                break

            self._set_status("Thinking...", False)
            try:
                response = self.assistant.handle_query(query)
            except Exception:
                logger.error("Browser UI failed while handling query", exc_info=True)
                response = "I hit an issue while processing that request."

            self._append_message("assistant", response)
            self._set_status("Listening...", True)

        if self._finish_loop(loop_id):
            logger.info("Browser UI listening loop stopped")

    def start_session(self) -> bool:
        with self.state_lock:
            if self.running:
                return False

            if self.worker_thread and self.worker_thread.is_alive():
                self.status_text = "Stopping... please wait"
                self.is_listening = False
                return False

            self.running = True
            self.loop_id += 1
            current_loop_id = self.loop_id
            self.status_text = "Listening..."
            self.is_listening = True

        self.worker_thread = threading.Thread(
            target=self._assistant_loop,
            args=(current_loop_id,),
            daemon=True,
        )
        self.worker_thread.start()
        logger.info("Browser UI session started")
        return True

    def stop_session(self) -> bool:
        with self.state_lock:
            if not self.running:
                return False

            self.running = False
            self.status_text = "Stopping..."
            self.is_listening = False

        logger.info("Browser UI session stopping requested")
        return True

    def clear_messages(self):
        with self.state_lock:
            self.messages = []
            self.next_message_id = 1

    def _make_handler(self):
        ui = self

        class UIRequestHandler(BaseHTTPRequestHandler):
            def _send_json(self, status_code: int, payload):
                body = json.dumps(payload).encode("utf-8")
                self.send_response(status_code)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(body)

            def _send_static(self, filename: str, content_type: str):
                file_path = ui.static_dir / filename
                if not file_path.exists():
                    self.send_error(HTTPStatus.NOT_FOUND, "Asset not found")
                    return

                body = file_path.read_bytes()
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", content_type)
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self):
                route = urlparse(self.path).path
                if route == "/":
                    self._send_static("index.html", "text/html; charset=utf-8")
                    return
                if route == "/assets/style.css":
                    self._send_static("style.css", "text/css; charset=utf-8")
                    return
                if route == "/assets/app.js":
                    self._send_static("app.js", "application/javascript; charset=utf-8")
                    return
                if route == "/api/state":
                    self._send_json(HTTPStatus.OK, ui._snapshot_state())
                    return

                self.send_error(HTTPStatus.NOT_FOUND, "Not found")

            def do_POST(self):
                route = urlparse(self.path).path
                body_length = int(self.headers.get("Content-Length", "0") or 0)
                if body_length:
                    self.rfile.read(body_length)

                if route == "/api/start":
                    changed = ui.start_session()
                    self._send_json(
                        HTTPStatus.OK,
                        {"ok": True, "changed": changed, "state": ui._snapshot_state()},
                    )
                    return
                if route == "/api/stop":
                    changed = ui.stop_session()
                    self._send_json(
                        HTTPStatus.OK,
                        {"ok": True, "changed": changed, "state": ui._snapshot_state()},
                    )
                    return
                if route == "/api/clear":
                    ui.clear_messages()
                    self._send_json(
                        HTTPStatus.OK,
                        {"ok": True, "changed": True, "state": ui._snapshot_state()},
                    )
                    return

                self.send_error(HTTPStatus.NOT_FOUND, "Not found")

            def log_message(self, format, *args):
                logger.debug("Browser UI request - " + format, *args)

        return UIRequestHandler

    def _build_server(self):
        handler = self._make_handler()
        try:
            return ThreadingHTTPServer((self.host, self.port), handler)
        except OSError:
            logger.warning(
                "Port %s unavailable, starting browser UI on a random local port",
                self.port,
            )
            return ThreadingHTTPServer((self.host, 0), handler)

    def run(self):
        self.server = self._build_server()
        host, port = self.server.server_address
        url = f"http://{host}:{port}"

        logger.info("Launching FRIDAY browser UI at %s", url)
        print(f"FRIDAY browser UI running at {url}")
        print("Press Ctrl+C to stop.")

        try:
            webbrowser.open(url)
        except Exception:
            logger.warning("Failed to auto-open browser tab", exc_info=True)

        try:
            self.server.serve_forever()
        except KeyboardInterrupt:
            logger.info("Browser UI interrupted by user")
        finally:
            self.stop_session()
            self.server.server_close()


def run_ui():
    app = FridayBrowserUI()
    app.run()
