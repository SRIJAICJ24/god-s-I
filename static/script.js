function setActiveLight(lightName, statusText) {
    const lights = document.querySelectorAll("[data-light]");
    lights.forEach((light) => {
        light.classList.toggle("active", light.dataset.light === lightName);
    });

    const statusElement = document.getElementById("lightStatusText");
    if (statusElement && statusText) {
        statusElement.textContent = statusText;
    }
}

function mapSignalToLight(finalSignal) {
    switch (finalSignal) {
        case "PEDESTRIAN_GREEN":
            return {
                light: "red",
                text: "Vehicle signal is red because pedestrians are allowed to cross.",
            };
        case "AMBULANCE_PRIORITY":
            return {
                light: "green",
                text: "Emergency vehicle priority is active, so road traffic keeps green.",
            };
        case "VEHICLE_GREEN":
        default:
            return {
                light: "green",
                text: "Vehicle signal is green because no pedestrian rule required a stop.",
            };
    }
}

function runTrafficLightSimulation() {
    const widget = document.getElementById("trafficLightWidget");
    if (!widget) {
        return;
    }

    const finalSignal = widget.dataset.finalSignal;
    const yellowDuration = Number(widget.dataset.yellowDuration || 2) * 1000;
    const finalState = mapSignalToLight(finalSignal);

    setActiveLight("yellow", "Transition phase: yellow is shown before the final decision.");

    window.setTimeout(() => {
        setActiveLight(finalState.light, finalState.text);
    }, yellowDuration);
}

document.addEventListener("DOMContentLoaded", () => {
    runTrafficLightSimulation();
});
