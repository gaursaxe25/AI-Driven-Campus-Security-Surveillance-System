from fastapi import FastAPI, Query
from fastapi.responses import StreamingResponse, HTMLResponse

from detection_engine import processor
from database import get_events

app = FastAPI(title="AI Campus Security System")


@app.get("/video_feed")
def video_feed():
    def generate():
        while True:
            if processor.current_frame is not None:
                yield (b"--frame\r\n"
                       b"Content-Type: image/jpeg\r\n\r\n" +
                       processor.current_frame + b"\r\n\r\n")
    return StreamingResponse(generate(), media_type="multipart/x-mixed-replace; boundary=frame")


@app.get("/stats")
def stats():
    return {"people_count": processor.current_count}


@app.get("/events")
def list_events(
    event_type: str | None = Query(None, description="restricted_violation, loitering, running, crowd_gathering"),
    camera_id: str | None = Query(None),
    start_time: str | None = Query(None, description="ISO format start time"),
    end_time: str | None = Query(None),
    limit: int = Query(50, ge=1, le=200)
):
    return get_events(event_type, camera_id, start_time, end_time, limit)


@app.get("/", response_class=HTMLResponse)
def home():
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Campus Security Dashboard</title>
        <style>
            body {font-family: Arial, sans-serif; margin: 20px; background: #f8f9fa;}
            h1 {color: #d32f2f;}
            img {border: 4px solid #d32f2f; max-width: 900px;}
        </style>
    </head>
    <body>
        <h1>🚨 AI Campus Security System</h1>
        <h2>Live Feed</h2>
        <img src="/video_feed" />
        <h3>People Count: <span id="count" style="color:red;font-size:1.5em;">0</span></h3>

        <h3>Recent Events (auto-refresh)</h3>
        <div id="events" style="background:white;padding:10px;border:1px solid #ccc;max-height:300px;overflow-y:auto;"></div>

        <script>
            async function update() {
                // Count
                const stats = await fetch('/stats').then(r => r.json());
                document.getElementById('count').innerText = stats.people_count;

                // Recent events
                const events = await fetch('/events?limit=8').then(r => r.json());
                let html = '<ul>';
                events.forEach(e => {
                    html += `<li><strong>${e.timestamp.slice(11,19)}</strong> | ${e.event_type} → ${e.details}</li>`;
                });
                html += '</ul>';
                document.getElementById('events').innerHTML = html;
            }
            setInterval(update, 1500);
            update();
        </script>
    </body>
    </html>
    """
    return HTMLResponse(html)