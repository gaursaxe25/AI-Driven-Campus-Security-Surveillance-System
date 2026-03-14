import threading
import uvicorn

from detection_engine import processor   # creates the processor instance
from api import app
from database import init_db

if __name__ == "__main__":
    init_db()
    print("🚀 Starting AI Campus Security System...")
    print("Live dashboard → http://127.0.0.1:8000")

    video_thread = threading.Thread(target=processor.process, daemon=True)
    video_thread.start()

    uvicorn.run(app, host="0.0.0.0", port=8000)