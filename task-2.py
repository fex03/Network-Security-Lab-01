"""HTTP Server: mini API."""

from http.server import BaseHTTPRequestHandler, HTTPServer
import urllib.parse
import json

PORT: int = 8080


class MyReqHandler(BaseHTTPRequestHandler):
    """HTTP request handler implementing a minimal notes REST API."""

    _notes_db: dict[int, str] = {}
    _next_note_id: int = 1

    def do_GET(self) -> None:
        """Handle incoming HTTP GET requests."""
        parsed_url: urllib.parse.ParseResult = urllib.parse.urlparse(self.path)
        path: str = parsed_url.path
        query: str = parsed_url.query

        if path == '/':
            self.send_response(200)
            self.end_headers()

        elif path == '/echo':
            params: dict[str, list[str]] = urllib.parse.parse_qs(query)

            text: str = ""

            if 'msg' in params:
                text = params['msg'][0]

            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()

            response_data: dict[str, str] = {"msg": text}
            self.wfile.write(json.dumps(response_data).encode('utf-8'))

        elif path.startswith('/notes/'):
            id_req: str = path[len('/notes/'):]

            if not id_req.isdigit() or int(id_req) not in MyReqHandler._notes_db:
                self.send_response(404)
                self.end_headers()
                return

            note_id: int = int(id_req)

            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()

            note_response: dict[str, int | str] = {"id": note_id, "text": MyReqHandler._notes_db[note_id]}
            self.wfile.write(json.dumps(note_response).encode('utf-8'))

        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self) -> None:
        """Handle incoming HTTP POST requests to create a new note."""
        parsed_url: urllib.parse.ParseResult = urllib.parse.urlparse(self.path)
        path: str = parsed_url.path

        if path != '/notes':
            self.send_response(404)
            self.end_headers()
            return

        else:
            content_type: str | None = self.headers.get('Content-Type')
            if content_type != 'application/json':
                self.send_response(415)
                self.end_headers()
                return

            content_length: int = int(self.headers.get('Content-Length', 0))
            body_bytes: bytes = self.rfile.read(content_length)

            try:
                data = json.loads(body_bytes.decode('utf-8'))
            except (json.JSONDecodeError, UnicodeDecodeError):
                self.send_response(400)
                self.end_headers()
                return

            if not isinstance(data, dict) or 'text' not in data or not isinstance(data['text'], str):
                self.send_response(400)
                self.end_headers()
                return

        note_id: int = MyReqHandler._next_note_id
        MyReqHandler._notes_db[note_id] = data['text']

        MyReqHandler._next_note_id += 1
        self.send_response(201)
        self.send_header('Content-type', 'application/json')
        self.end_headers()

        response_data: dict[str, int] = {"id": note_id}
        self.wfile.write(json.dumps(response_data).encode('utf-8'))

    def do_DELETE(self) -> None:
        """Handle incoming HTTP DELETE requests to remove an existing note."""
        parsed_url: urllib.parse.ParseResult = urllib.parse.urlparse(self.path)
        path: str = parsed_url.path

        if path.startswith('/notes/'):
            id_req: str = path[len('/notes/'):]

            if not id_req.isdigit() or int(id_req) not in MyReqHandler._notes_db:
                self.send_response(404)
                self.end_headers()
                return

            del MyReqHandler._notes_db[int(id_req)]

            self.send_response(204)
            self.end_headers()

        else:
            self.send_response(404)
            self.end_headers()
            return

    def send_error(self, code: int, message: str | None = None, explain: str | None = None) -> None:
        """Send and log an HTTP error response, returning 405 for unsupported 
        methods on notes routes."""
        if code == 501:
            path: str = urllib.parse.urlparse(self.path).path
            if path == '/notes' or path.startswith('/notes/'):
                self.send_response(405)
                self.end_headers()
                return

        super().send_error(code, message, explain)


def main() -> None:
    """Instantiate and run the HTTP server."""
    server: HTTPServer = HTTPServer(('', PORT), MyReqHandler)
    print(f"Server is listening on port {PORT}...")

    server.serve_forever()


if __name__ == "__main__":
    main()