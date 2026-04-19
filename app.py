import os
import uuid

from flask import Flask, flash, redirect, render_template, request, url_for
from werkzeug.utils import secure_filename

from utils.config import (
    ALLOWED_EXTENSIONS,
    DEFAULT_PEDESTRIAN_THRESHOLD,
    DEFAULT_WAIT_TIME_THRESHOLD,
    MAX_CONTENT_LENGTH,
    UPLOAD_FOLDER,
    YELLOW_DURATION,
)
from utils.signal_logic import determine_signal
from utils.video_processor import process_video


app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = MAX_CONTENT_LENGTH
app.secret_key = "smart-pedestrian-simulator-demo"

os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)


def allowed_file(filename):
    """Return True when the uploaded file has an allowed video extension."""
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def parse_int_field(field_name, default_value):
    """Safely parse an integer form field and fall back to a default value."""
    raw_value = request.form.get(field_name, "").strip()
    try:
        value = int(raw_value)
        return max(0, value)
    except (TypeError, ValueError):
        return default_value


@app.route("/")
def index():
    """Render the upload form with beginner-friendly default values."""
    return render_template(
        "index.html",
        default_pedestrian_threshold=DEFAULT_PEDESTRIAN_THRESHOLD,
        default_wait_time_threshold=DEFAULT_WAIT_TIME_THRESHOLD,
        yellow_duration=YELLOW_DURATION,
    )


@app.route("/process", methods=["POST"])
def process_upload():
    """Handle upload, run video analysis, and render the results page."""
    uploaded_file = request.files.get("video_file")

    if not uploaded_file or uploaded_file.filename == "":
        flash("Please choose a video file before clicking Process.")
        return redirect(url_for("index"))

    if not allowed_file(uploaded_file.filename):
        flash("Invalid file type. Please upload mp4, avi, mov, or mkv video.")
        return redirect(url_for("index"))

    pedestrian_threshold = parse_int_field(
        "pedestrian_threshold", DEFAULT_PEDESTRIAN_THRESHOLD
    )
    wait_time_threshold = parse_int_field(
        "wait_time_threshold", DEFAULT_WAIT_TIME_THRESHOLD
    )
    ambulance_override = request.form.get("ambulance_override") == "on"

    safe_name = secure_filename(uploaded_file.filename)
    unique_name = f"{uuid.uuid4().hex}_{safe_name}"
    saved_path = os.path.join(app.config["UPLOAD_FOLDER"], unique_name)

    try:
        uploaded_file.save(saved_path)

        video_summary = process_video(saved_path)
        decision = determine_signal(
            waiting_count=video_summary["waiting_count"],
            waiting_time=video_summary["waiting_time"],
            ambulance_override=ambulance_override,
            crossing_active=video_summary["crossing_active"],
            pedestrian_threshold=pedestrian_threshold,
            wait_time_threshold=wait_time_threshold,
            yellow_duration=YELLOW_DURATION,
        )
    except ValueError as exc:
        if os.path.exists(saved_path):
            os.remove(saved_path)
        flash(str(exc))
        return redirect(url_for("index"))
    except Exception:
        if os.path.exists(saved_path):
            os.remove(saved_path)
        flash("Video processing failed. Please try another sample video.")
        return redirect(url_for("index"))

    return render_template(
        "result.html",
        video_url=url_for("static", filename=f"uploads/{unique_name}"),
        original_filename=safe_name,
        pedestrian_threshold=pedestrian_threshold,
        wait_time_threshold=wait_time_threshold,
        ambulance_override=ambulance_override,
        video_summary=video_summary,
        decision=decision,
    )


@app.errorhandler(413)
def file_too_large(_error):
    """Show a friendly message when the uploaded file is too large."""
    flash("The uploaded file is too large. Please choose a smaller video.")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
