import cv2
import numpy as np
import time
import math
from ultralytics import YOLO

from config import *
from database import log_event

class SecurityProcessor:
    def __init__(self):
        self.model = YOLO("yolov8n.pt")  # auto-downloads on first run
        self.cap = cv2.VideoCapture(CAMERA_SOURCE)
        if not self.cap.isOpened():
            raise ValueError(f"Cannot open camera source: {CAMERA_SOURCE}")

        self.zone_points = ZONE_POINTS
        self.camera_id = CAMERA_ID
        self.track_states = {}          # track_id → state dict
        self.last_crowd_ts = 0.0

        self.current_frame = None       # JPEG bytes for streaming
        self.current_count = 0

    def is_in_zone(self, center):
        return cv2.pointPolygonTest(
            np.array(self.zone_points, dtype=np.int32), center, False
        ) >= 0

    def log_event(self, event_type: str, details: str, track_id: int | None = None):
        log_event(self.camera_id, event_type, details, track_id)

    def process(self):
        """Main real-time processing loop (runs in background thread)"""
        while True:
            ret, frame = self.cap.read()
            if not ret:
                time.sleep(0.1)
                continue

            results = self.model.track(
                frame, persist=True, classes=[0], verbose=False
            )
            annotated = frame.copy()

            # Draw restricted zone
            if self.zone_points:
                pts = np.array(self.zone_points, np.int32).reshape((-1, 1, 2))
                cv2.polylines(annotated, [pts], True, (0, 0, 255), 3)

            now = time.time()
            active_tracks = []

            for box in results[0].boxes if results and results[0].boxes is not None else []:
                if box.id is None:
                    continue
                track_id = int(box.id[0])
                x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
                center = ((x1 + x2) // 2, (y1 + y2) // 2)

                cv2.rectangle(annotated, (x1, y1), (x2, y2), (0, 255, 0), 2)
                cv2.putText(annotated, f"ID:{track_id}", (x1, y1 - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

                in_zone = self.is_in_zone(center)

                # Initialise state
                if track_id not in self.track_states:
                    self.track_states[track_id] = {
                        "in_zone": False,
                        "zone_enter_ts": None,
                        "last_pos": None,
                        "last_ts": None,
                        "loiter_logged": False
                    }
                state = self.track_states[track_id]

                # Restricted area violation
                if in_zone and not state["in_zone"]:
                    self.log_event(
                        "restricted_violation",
                        f"Person {track_id} entered restricted zone",
                        track_id
                    )

                # Loitering
                if in_zone:
                    if state["zone_enter_ts"] is None:
                        state["zone_enter_ts"] = now
                    if (now - state["zone_enter_ts"] > LOITER_TIME and
                            not state["loiter_logged"]):
                        self.log_event(
                            "loitering",
                            f"Person {track_id} loitering for {now - state['zone_enter_ts']:.1f}s",
                            track_id
                        )
                        state["loiter_logged"] = True
                else:
                    state["zone_enter_ts"] = None
                    state["loiter_logged"] = False

                state["in_zone"] = in_zone

                # Running detection
                if state["last_pos"] and state["last_ts"]:
                    dx = center[0] - state["last_pos"][0]
                    dy = center[1] - state["last_pos"][1]
                    dist = math.hypot(dx, dy)
                    dt = now - state["last_ts"]
                    if dt > 0 and dist / dt > RUN_SPEED_THRESH:
                        self.log_event(
                            "running",
                            f"Person {track_id} running ({dist/dt:.1f} px/s)",
                            track_id
                        )

                state["last_pos"] = center
                state["last_ts"] = now
                active_tracks.append(track_id)

            # People counting + crowd detection
            self.current_count = len(active_tracks)
            cv2.putText(annotated, f"Count: {self.current_count}", (10, 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 0, 0), 3)

            if (self.current_count > CROWD_THRESH and
                    now - self.last_crowd_ts > ALERT_COOLDOWN):
                self.log_event(
                    "crowd_gathering",
                    f"{self.current_count} people detected (crowd gathering)",
                    None
                )
                self.last_crowd_ts = now

            # Encode for streaming
            _, buffer = cv2.imencode(".jpg", annotated)
            self.current_frame = buffer.tobytes()

            # Control frame rate (~30 FPS)
            time.sleep(0.03)


# Global instance (imported by api.py and main.py)
processor = SecurityProcessor()