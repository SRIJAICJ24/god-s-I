import os

import cv2
import numpy as np

from utils.config import (
    CROSSING_ZONE_HEIGHT_RATIO,
    CROSSING_ZONE_WIDTH_RATIO,
    MAX_FRAME_WIDTH,
    TARGET_SAMPLES_PER_SECOND,
    WAITING_ZONE_HEIGHT_RATIO,
    WAITING_ZONE_SIDE,
    WAITING_ZONE_WIDTH_RATIO,
)


def load_video(video_path):
    """Open the video and return the capture object with basic metadata."""
    capture = cv2.VideoCapture(video_path)
    if not capture.isOpened():
        raise ValueError("The uploaded video could not be opened by OpenCV.")

    fps = capture.get(cv2.CAP_PROP_FPS)
    total_frames = int(capture.get(cv2.CAP_PROP_FRAME_COUNT))

    if fps is None or fps <= 0:
        fps = 10.0

    duration_seconds = total_frames / fps if total_frames > 0 else 0

    return capture, {"fps": fps, "total_frames": total_frames, "duration_seconds": duration_seconds}


def resize_frame(frame):
    """Resize wide frames to keep detection faster on basic systems."""
    height, width = frame.shape[:2]
    if width <= MAX_FRAME_WIDTH:
        return frame

    scale = MAX_FRAME_WIDTH / float(width)
    new_size = (int(width * scale), int(height * scale))
    return cv2.resize(frame, new_size)


def get_sample_step(fps):
    """Sample roughly once per second to keep processing simple."""
    return max(1, int(round(fps / TARGET_SAMPLES_PER_SECOND)))


def build_zones(frame_shape):
    """Create simple rectangular waiting and crossing zones for the demo."""
    frame_height, frame_width = frame_shape[:2]

    waiting_zone_width = int(frame_width * WAITING_ZONE_WIDTH_RATIO)
    waiting_zone_height = int(frame_height * WAITING_ZONE_HEIGHT_RATIO)

    if WAITING_ZONE_SIDE == "left":
        waiting_x1 = 0
        waiting_x2 = waiting_zone_width
    else:
        waiting_x1 = frame_width - waiting_zone_width
        waiting_x2 = frame_width

    waiting_y1 = frame_height - waiting_zone_height
    waiting_y2 = frame_height

    crossing_zone_width = int(frame_width * CROSSING_ZONE_WIDTH_RATIO)
    crossing_zone_height = int(frame_height * CROSSING_ZONE_HEIGHT_RATIO)
    crossing_x1 = (frame_width - crossing_zone_width) // 2
    crossing_x2 = crossing_x1 + crossing_zone_width
    crossing_y1 = frame_height - crossing_zone_height - int(frame_height * 0.15)
    crossing_y2 = crossing_y1 + crossing_zone_height

    waiting_zone = (waiting_x1, waiting_y1, waiting_x2, waiting_y2)
    crossing_zone = (crossing_x1, max(0, crossing_y1), crossing_x2, min(frame_height, crossing_y2))
    return waiting_zone, crossing_zone


def build_person_detector():
    """Create OpenCV's built-in HOG person detector."""
    hog = cv2.HOGDescriptor()
    hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())
    return hog


def detect_people_hog(hog, frame):
    """Run the lightweight person detector on the sampled frame."""
    boxes, _weights = hog.detectMultiScale(
        frame,
        winStride=(8, 8),
        padding=(8, 8),
        scale=1.05,
    )
    return boxes


def point_in_zone(point_x, point_y, zone):
    """Return True when a point lies inside the given rectangular zone."""
    x1, y1, x2, y2 = zone
    return x1 <= point_x <= x2 and y1 <= point_y <= y2


def count_people_in_zone(boxes, zone):
    """Count detected people whose bounding-box centers fall inside a zone."""
    count = 0
    for x, y, w, h in boxes:
        center_x = x + (w / 2)
        center_y = y + (h / 2)
        if point_in_zone(center_x, center_y, zone):
            count += 1
    return count


def estimate_motion_counts(subtractor, frame, waiting_zone, crossing_zone):
    """Fallback demo estimator based on moving foreground regions."""
    mask = subtractor.apply(frame)
    mask = cv2.GaussianBlur(mask, (5, 5), 0)
    _, mask = cv2.threshold(mask, 200, 255, cv2.THRESH_BINARY)

    waiting_count = estimate_zone_count_from_mask(mask, waiting_zone)
    crossing_count = estimate_zone_count_from_mask(mask, crossing_zone)
    return waiting_count, crossing_count


def estimate_zone_count_from_mask(mask, zone):
    """Approximate a person count by splitting large moving regions into rough groups."""
    x1, y1, x2, y2 = zone
    zone_mask = mask[y1:y2, x1:x2]

    contours, _ = cv2.findContours(zone_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    estimated_count = 0

    for contour in contours:
        area = cv2.contourArea(contour)
        if area < 400:
            continue

        # Divide the moving area into coarse human-sized blocks.
        estimated_count += max(1, int(round(area / 3500.0)))

    return min(estimated_count, 12)


def summarize_measurements(waiting_counts, crossing_counts, sample_interval_seconds):
    """Convert sampled frame measurements into a clean summary dictionary."""
    if not waiting_counts:
        raise ValueError("No readable frames were sampled from the uploaded video.")

    waiting_frames = sum(1 for count in waiting_counts if count > 0)
    crossing_frames = sum(1 for count in crossing_counts if count > 0)
    peak_waiting_count = max(waiting_counts)
    average_waiting_count = float(np.mean(waiting_counts))

    return {
        "waiting_count": int(peak_waiting_count),
        "average_waiting_count": round(average_waiting_count, 1),
        "peak_waiting_count": int(peak_waiting_count),
        "waiting_time": round(waiting_frames * sample_interval_seconds, 1),
        "crossing_active": crossing_frames > 0,
        "crossing_samples": int(crossing_frames),
    }


def process_video(video_path):
    """Sample the uploaded video and return beginner-friendly pedestrian estimates."""
    if not os.path.exists(video_path):
        raise ValueError("The uploaded video file could not be found on disk.")

    capture, metadata = load_video(video_path)
    hog = build_person_detector()
    subtractor = cv2.createBackgroundSubtractorMOG2(history=100, varThreshold=32, detectShadows=False)

    sample_step = get_sample_step(metadata["fps"])
    sample_interval_seconds = sample_step / metadata["fps"]

    hog_waiting_counts = []
    hog_crossing_counts = []
    motion_waiting_counts = []
    motion_crossing_counts = []

    sampled_frames = 0
    first_processed_shape = None

    try:
        frame_index = 0

        while True:
            success, frame = capture.read()
            if not success:
                break

            if frame_index % sample_step != 0:
                frame_index += 1
                continue

            frame = resize_frame(frame)
            if first_processed_shape is None:
                first_processed_shape = frame.shape

            waiting_zone, crossing_zone = build_zones(frame.shape)

            boxes = detect_people_hog(hog, frame)
            hog_waiting_counts.append(count_people_in_zone(boxes, waiting_zone))
            hog_crossing_counts.append(count_people_in_zone(boxes, crossing_zone))

            motion_waiting, motion_crossing = estimate_motion_counts(
                subtractor, frame, waiting_zone, crossing_zone
            )
            motion_waiting_counts.append(motion_waiting)
            motion_crossing_counts.append(motion_crossing)

            sampled_frames += 1
            frame_index += 1
    finally:
        capture.release()

    if sampled_frames == 0:
        raise ValueError("No frames could be sampled from the uploaded video.")

    use_hog_results = any(count > 0 for count in hog_waiting_counts + hog_crossing_counts)

    if use_hog_results:
        summary = summarize_measurements(
            hog_waiting_counts, hog_crossing_counts, sample_interval_seconds
        )
        detection_mode = "OpenCV HOG person detector"
    else:
        summary = summarize_measurements(
            motion_waiting_counts, motion_crossing_counts, sample_interval_seconds
        )
        detection_mode = "Fallback motion-based demo estimation"

    waiting_zone_note = (
        "Waiting zone is assumed near the lower-right side of the frame."
        if WAITING_ZONE_SIDE == "right"
        else "Waiting zone is assumed near the lower-left side of the frame."
    )

    summary.update(
        {
            "video_name": os.path.basename(video_path),
            "detection_mode": detection_mode,
            "duration_seconds": round(metadata["duration_seconds"], 1),
            "sample_interval_seconds": round(sample_interval_seconds, 2),
            "sampled_frames": sampled_frames,
            "waiting_zone_note": waiting_zone_note,
            "crossing_zone_note": "Crossing zone is approximated as a central rectangle in the frame.",
            "frame_size": (
                f"{first_processed_shape[1]} x {first_processed_shape[0]}"
                if first_processed_shape is not None
                else "Unknown"
            ),
        }
    )

    return summary
