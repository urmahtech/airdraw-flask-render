"""
app.py — AirDraw (Flask, stateless version)
---------------------------------------------
This version keeps the drawing canvas entirely in the browser (client-side
<canvas>). The server does ONE job per request: decode a webcam frame,
run MediaPipe hand tracking on it, and return the fingertip positions +
detected gesture as JSON. No server-side session/canvas state at all.

Why this matters for hosting: serverless platforms (Vercel, etc.) run
each request on a potentially different instance, so anything stored in
server memory between requests can vanish or get out of sync. Since this
version stores nothing between requests, it works the same way on a
traditional server, a container platform, or a serverless function.
"""

import base64

import cv2
import numpy as np
from flask import Flask, render_template, request, jsonify

from src.hand_tracker import HandTracker

app = Flask(__name__)

# One tracker instance per process. fingers_up()/get_gesture() are pure
# functions of the landmarks passed in, so sharing this across requests
# is safe even though multiple frames may be processed concurrently on a
# threaded/gunicorn worker; MediaPipe's VIDEO mode wants monotonically
# increasing timestamps, which HandTracker derives from wall-clock time.
tracker = HandTracker()

FLIP_CAMERA = True


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/process", methods=["POST"])
def process():
    data = request.get_json(silent=True)
    if not data or "image" not in data:
        return jsonify({"error": "no image"}), 400

    img_b64 = data["image"].split(",", 1)[-1]
    img_bytes = base64.b64decode(img_b64)
    np_arr = np.frombuffer(img_bytes, np.uint8)
    img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
    if img is None:
        return jsonify({"error": "decode failed"}), 400

    if FLIP_CAMERA:
        img = cv2.flip(img, 1)

    h, w, _ = img.shape

    tracker.find_hands(img, draw=False)
    landmarks = tracker.get_landmark_positions(img)

    if not landmarks:
        return jsonify({"hand_found": False})

    fingers = tracker.fingers_up(landmarks)
    gesture = tracker.get_gesture(fingers)

    index_x, index_y = landmarks[8][1], landmarks[8][2]
    middle_x, middle_y = landmarks[12][1], landmarks[12][2]

    return jsonify({
        "hand_found": True,
        "gesture": gesture,
        "index": [index_x / w, index_y / h],
        "middle": [middle_x / w, middle_y / h],
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
