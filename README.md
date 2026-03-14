# AI-Driven Campus Security Surveillance System

Fully functional prototype with:
- Real-time YOLOv8 person detection + tracking
- Virtual restricted zone with entry & loitering alerts
- People counting
- Suspicious activity (running, crowd gathering)
- SQLite event logging
- Live MJPEG stream + interactive dashboard
- REST API for searching events

## Quick Start
```bash
python -m venv venv
source venv/bin/activate    # Windows: venv\Scripts\activate
pip install -r requirements.txt
python main.py