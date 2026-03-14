CAMERA_SOURCE = 0                    # 0 = webcam, or "video.mp4", or RTSP URL
CAMERA_ID = "campus_cam_1"

# Virtual restricted zone (adjust these points to your camera resolution)
# Example for 640x480 frame – change as needed
ZONE_POINTS = [(200, 150), (600, 150), (600, 400), (200, 400)]

LOITER_TIME = 10.0          # seconds
RUN_SPEED_THRESH = 30.0     # pixels per second (tune to your camera)
CROWD_THRESH = 8
ALERT_COOLDOWN = 5.0        # seconds between same-type alerts