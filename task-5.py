"""Onion: hidden service"""
 
from flask import Flask, Response, request, make_response

PORT = 8090

app = Flask(__name__)

token = ""


@app.route("/")
def hello_world() -> str:
    """Return a basic HTML health-check response."""
    return "<p>OK</p>"


@app.route('/claim', methods=['POST'])
def claim_post() -> Response:
    """Store the raw request body as the current token."""
    global token
    token = request.get_data(as_text=True)
    resp = make_response("OK", 200)
    return resp


@app.route('/claim', methods=['GET'])
def claim_get() -> Response:
    """Return the stored token as plain text."""
    resp = make_response(f"{token}", 200)
    resp.mimetype = "text/plain"
    return resp


if (__name__ == '__main__'):
    app.run(host='0.0.0.0', port=PORT)