"""HTTPS: TLS, session and mTLS"""
from flask import Flask, Response, request, make_response, abort, jsonify
from ssl import create_default_context, Purpose, CERT_REQUIRED, SSLContext
from typing import Any

PORT: int = 8443

app: Flask = Flask(__name__)


ctx: SSLContext = create_default_context(purpose=Purpose.CLIENT_AUTH, cafile="ca.crt")
ctx.verify_mode = CERT_REQUIRED
ctx.load_cert_chain('server.crt', 'server.key')


@app.route("/")
def hello_world() -> str:
    """Return a basic health-check response."""
    return "OK"


@app.route('/login', methods=['POST'])
def login() -> Response:
    """Authenticate credentials and set a session cookie."""
    login: dict[str, Any] | None = request.get_json()

    if login == None or login.get('user') == None:
        abort(401)

    if login.get('password') == "netsec":
        resp: Response = make_response(jsonify({"message": "OK"}), 200)
        resp.set_cookie(key='session', value=login.get('user'), secure=True, httponly=True)
        return resp
    else:
        abort(401)


@app.route('/me', methods=['GET'])
def me() -> Response:
    """Return the authenticated user from the session cookie."""
    user: str | None = request.cookies.get('session')
    if user == None:
        abort(401)
    else:
        resp: Response = make_response(jsonify({"user": user}), 200)
        return resp


if (__name__ == '__main__'):
    app.run(host='0.0.0.0', port=PORT, ssl_context=('server.crt', 'server.key'))