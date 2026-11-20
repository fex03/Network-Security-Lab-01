from flask import Flask, request, make_response, abort, jsonify

PORT = 8090

app = Flask(__name__)

token = ""

@app.route("/")
def hello_world():
    return "<p>OK</p>"

@app.route('/claim', methods=['POST'])
def claim_post():
    global token
    token = request.get_data(as_text=True)
    resp = make_response("OK", 200)
    return resp

@app.route('/claim', methods=['GET'])
def claim_get():
    resp = make_response(f"{token}", 200)
    resp.mimetype = "text/plain"
    return resp
    

if (__name__=='__main__'):
    app.run(host='0.0.0.0', port=PORT)
