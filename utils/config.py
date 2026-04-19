import os


BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")

DEFAULT_PEDESTRIAN_THRESHOLD = 8
DEFAULT_WAIT_TIME_THRESHOLD = 20
YELLOW_DURATION = 2

ALLOWED_EXTENSIONS = {"mp4", "avi", "mov", "mkv"}
MAX_CONTENT_LENGTH = 100 * 1024 * 1024

# Demo zone assumptions used by the video processor.
WAITING_ZONE_SIDE = "right"
WAITING_ZONE_WIDTH_RATIO = 0.28
WAITING_ZONE_HEIGHT_RATIO = 0.35
CROSSING_ZONE_WIDTH_RATIO = 0.30
CROSSING_ZONE_HEIGHT_RATIO = 0.35

# Sampling settings keep processing lighter for beginner machines.
MAX_FRAME_WIDTH = 720
TARGET_SAMPLES_PER_SECOND = 1.0
