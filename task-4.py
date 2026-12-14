"""HTTP/3: QUIC"""

import asyncio
from quart import Quart, Response, request, make_response
from hypercorn.config import Config
from hypercorn.asyncio import serve
from hashlib import sha256

app = Quart(__name__)


async def main() -> None:
    """Configure and serve the Quart app over HTTP/1.1, HTTP/2, and HTTP/3 (QUIC)."""
    config = Config()
    config.bind = ["0.0.0.0:4433"]
    config.quic_bind = ["0.0.0.0:4433"]

    config.certfile = "cert.pem"
    config.keyfile = "key.pem"

    await serve(app, config)


@app.route('/', methods=['GET'])
async def get() -> Response:
    """Return OK and advertise HTTP/3 via Alt-Svc when not already using HTTP/3."""
    version = request.http_version
    response = await make_response("Ok", 200)
    if version != "3":
        response.headers["Alt-Svc"] = 'h3=":4433"'
    return response


@app.route('/proto', methods=['GET'])
async def get_proto() -> Response:
    """Return the HTTP protocol version used for the request."""
    version = request.http_version
    response = await make_response(f"HTTP/{version}", 200)
    return response


@app.route('/hash', methods=['POST'])
async def post_hash() -> Response:
    """Return the SHA-256 hex digest of the raw POST request body."""
    body = await request.get_data()
    hashed_body = sha256(body)
    hex_body = hashed_body.hexdigest()
    response = await make_response(f"{hex_body}", 200)
    return response


if __name__ == "__main__":
    asyncio.run(main())