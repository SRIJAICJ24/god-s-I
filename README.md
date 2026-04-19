# Smart Pedestrian Traffic Signal Simulator

## Project Overview
This is a beginner-friendly full-stack mini project built with Flask, HTML, CSS, JavaScript, and OpenCV.

The user uploads a local traffic or pedestrian crossing video, and the system estimates:

- how many pedestrians are waiting
- how long they appear to be waiting
- whether pedestrians may already be crossing
- whether emergency priority is manually enabled

Based on these values, the app applies simple rule-based signal logic and simulates the final traffic light decision.

## Features
- Simple web interface for local video upload
- Configurable pedestrian count threshold
- Configurable wait-time threshold
- Emergency vehicle priority (simulated for demo)
- OpenCV-based frame sampling and pedestrian estimation
- OpenCV HOG person detector as the first detection method
- Fallback motion-based demo estimation when the HOG detector does not find people
- Traffic light visual with red, yellow, and green circles
- Decision log that explains which rule fired
- Clean modular code suitable for study and mini-project presentation

## Technologies Used
- Frontend: HTML, CSS, JavaScript
- Backend: Python Flask
- Video Processing: OpenCV

## Folder Structure
```text
Smart Pedestrian Traffic Signal Simulator/
|-- app.py
|-- README.md
|-- requirements.txt
|-- static/
|   |-- script.js
|   |-- style.css
|   `-- uploads/
|-- templates/
|   |-- index.html
|   `-- result.html
`-- utils/
    |-- config.py
    |-- signal_logic.py
    `-- video_processor.py
```

## Detection Approach
This project keeps detection simple so it remains suitable for beginners.

### 1. Preferred method: OpenCV HOG person detector
The app first uses OpenCV's built-in HOG person detector on sampled frames. This is a practical beginner-level pretrained detector because it does not require training a model or downloading complex dependencies.

### 2. Fallback method: motion-based demo estimation
If the HOG detector does not find any people in the sampled frames, the app switches to a simpler motion-based estimation approach using foreground detection.

This fallback is only a demo approximation. It helps keep the project runnable even when person detection is weak for a particular video.

## Zone Assumptions
This project uses fixed demo zones to keep the logic easy to understand:

- Waiting zone: lower-right side of the video frame
- Crossing zone: center area of the frame

These zones are simple assumptions, not real-world calibrated regions.

## Signal Rules Implemented
The app applies the rules in this exact order:

1. If emergency priority is enabled, final signal is `AMBULANCE_PRIORITY`
2. Else if pedestrians are already crossing, final signal is `PEDESTRIAN_GREEN`
3. Else if waiting count is greater than or equal to the pedestrian threshold, final signal is `PEDESTRIAN_GREEN`
4. Else if waiting count is above zero and wait time is greater than or equal to the wait-time threshold, final signal is `PEDESTRIAN_GREEN`
5. Else final signal is `VEHICLE_GREEN`

The frontend always shows a short yellow transition before the final visual state.

## Setup Steps
1. Open a terminal in the project folder.
2. Create a virtual environment:

```bash
python -m venv venv
```

3. Activate the virtual environment:

### Windows
```bash
venv\Scripts\activate
```

### macOS / Linux
```bash
source venv/bin/activate
```

4. Install dependencies:

```bash
pip install -r requirements.txt
```

## How to Run
1. Start the Flask app:

```bash
python app.py
```

2. Open your browser and go to:

```text
http://127.0.0.1:5000/
```

3. Upload a sample video and click **Process Video**.

## Notes for Demo and Viva
- Emergency vehicle handling is manual in version 1 and is clearly labeled as simulated.
- Waiting time is estimated from sampled frames, not tracked person-by-person.
- Pedestrian detection quality depends on the uploaded video angle, lighting, and size of people in the scene.
- The fallback mode is meant for classroom demonstration, not production traffic control.

## Future Improvements
- Add a better deep-learning-based person detector
- Let the user draw the waiting zone and crossing zone manually
- Add frame annotations and charts
- Support near-real-time webcam input
- Add better pedestrian tracking instead of simple frame sampling

## How the Main Files Work
- `app.py`: Flask routes, upload handling, error handling, and template rendering
- `utils/config.py`: default settings and simple constants
- `utils/video_processor.py`: frame sampling, zone-based estimation, and result summary
- `utils/signal_logic.py`: pure rule-based decision logic
- `templates/index.html`: upload form and project introduction
- `templates/result.html`: video preview, result cards, decision log, and signal widget
- `static/style.css`: page styling and traffic light design
- `static/script.js`: yellow transition and final light activation

## Disclaimer
This project is a learning-oriented simulator for a college mini project. It is not a real traffic management system.
