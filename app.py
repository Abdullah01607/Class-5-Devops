from flask import Flask, jsonify, render_template

app = Flask(__name__)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/health")
def health():
    return jsonify(status="ok")


@app.route("/api/hello/<name>")
def hello(name):
    return jsonify(message=f"Hello, {name}!")


if __name__ == "__main__":
    # Local development only. On EC2, Gunicorn runs the app.
    app.run(host="0.0.0.0", port=5000, debug=True)
