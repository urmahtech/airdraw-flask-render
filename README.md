# AirDraw — Flask Version (Stateless)

A browser-based hand-tracking drawing app. No WebRTC, no STUN/TURN — the
browser sends webcam frames to the server over plain HTTP, and the
drawing itself is kept entirely in the browser's own `<canvas>`. The
server only does one thing: detect the hand landmarks and gesture in a
frame and return them as JSON. It stores nothing between requests.

This matters for hosting: since there is no server-side session state,
the app behaves identically whether it's deployed to a traditional
always-on server, a container platform, or a serverless platform where
each request might land on a different instance.

## How it works

1. Open the page → click **"Start Your AirDraw"**.
2. Camera permission is requested, the page goes fullscreen, and the
   mirrored camera feed appears with a color toolbar and Fullscreen/Stop
   controls.
3. Each frame is captured client-side and POSTed to `/process`.
4. The server decodes it, runs MediaPipe hand tracking, and returns the
   index/middle fingertip positions (as fractions of frame width/height)
   plus the detected gesture — draw / select / clear / idle.
5. The browser draws directly onto its own canvas based on that result.
   Looped at roughly 8 fps.

## Local run

```bash
pip install -r requirements.txt
python app.py
```

Open http://localhost:5000 in your browser.

## Deploy for a shareable demo link

### Option A — Vercel (free, no credit card, serverless)

1. Push this folder to a GitHub repo.
2. Go to https://vercel.com → sign up (GitHub login) → **"Add New Project"**
   → import your repo.
3. Vercel auto-detects `vercel.json` and the Python runtime — no extra
   config needed. Click **Deploy**.
4. You'll get a public URL like `https://<project>.vercel.app`.
5. Note: Vercel's free Hobby plan has a function execution time limit
   (10s by default) and a 4 CPU-hour/month budget — fine for a demo,
   but if MediaPipe's first request feels slow that's the "cold start"
   of the function warming up; subsequent requests are fast.

### Option B — Northflank (free, Docker-based)

1. Push this folder (with the included `Dockerfile`) to GitHub.
2. On https://northflank.com, create a project → **Create Service** →
   **Combined** service → connect your repo.
3. Build options: select **Dockerfile**.
4. Networking: add a public port **8000**.
5. Deploy — you'll get a `*.code.run` URL.

### Option C — PythonAnywhere

⚠️ Free tier has a small disk quota (~512MB); `mediapipe` + `opencv`
together can be tight. If install fails on quota, use Vercel or
Northflank instead.

1. Clone the repo in a PythonAnywhere Bash console, create a virtualenv,
   `pip install -r requirements.txt`.
2. Web tab → **Add a new web app** → Manual configuration → Python 3.10.
3. Point the WSGI file's `application` at this project's `app.py`.
4. Set the virtualenv path, reload.

## Notes

- No server-side state means multiple people can use the same deployed
  link at once without their drawings interfering with each other — each
  browser only ever draws on its own canvas.
- Frame rate is throttled to ~8 fps (`SEND_INTERVAL_MS` in
  `templates/index.html`) to keep bandwidth and server load low.
- The deployed link must be HTTPS for the browser to allow camera access
  (Vercel, Northflank, and PythonAnywhere all provide this automatically).
