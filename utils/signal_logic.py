TRANSITION_YELLOW = "TRANSITION_YELLOW"
VEHICLE_GREEN = "VEHICLE_GREEN"
PEDESTRIAN_GREEN = "PEDESTRIAN_GREEN"
AMBULANCE_PRIORITY = "AMBULANCE_PRIORITY"


def determine_signal(
    waiting_count,
    waiting_time,
    ambulance_override,
    crossing_active,
    pedestrian_threshold,
    wait_time_threshold,
    yellow_duration,
):
    """Apply the project rules and return a traceable decision summary."""
    decision_log = [
        f"Inputs received: waiting_count={waiting_count}, waiting_time={waiting_time:.1f}s, "
        f"ambulance_override={ambulance_override}, crossing_active={crossing_active}."
    ]

    if ambulance_override:
        final_signal = AMBULANCE_PRIORITY
        explanation = (
            "Emergency vehicle priority is active, so road traffic keeps priority "
            "and pedestrian logic is temporarily overridden."
        )
        decision_log.append(
            "Rule 1 fired: ambulance override is enabled, so the system selected AMBULANCE_PRIORITY."
        )
    elif crossing_active:
        final_signal = PEDESTRIAN_GREEN
        explanation = (
            "Pedestrians appear to be in the crossing zone, so the simulator keeps "
            "the pedestrian phase active and avoids switching back too early."
        )
        decision_log.append(
            "Rule 2 fired: crossing_active is True, so the system selected PEDESTRIAN_GREEN."
        )
    elif waiting_count >= pedestrian_threshold:
        final_signal = PEDESTRIAN_GREEN
        explanation = (
            "The waiting pedestrian count reached the configured threshold, so "
            "vehicles are stopped and pedestrians are allowed to cross."
        )
        decision_log.append(
            "Rule 3 fired: waiting_count is greater than or equal to the pedestrian threshold."
        )
    elif waiting_count > 0 and waiting_time >= wait_time_threshold:
        final_signal = PEDESTRIAN_GREEN
        explanation = (
            "The waiting count is below the threshold, but pedestrians have waited "
            "long enough to trigger a fair crossing phase."
        )
        decision_log.append(
            "Rule 4 fired: pedestrians are waiting and the wait time reached the configured limit."
        )
    else:
        final_signal = VEHICLE_GREEN
        explanation = (
            "No pedestrian rule was strong enough to stop vehicles, so the road "
            "signal remains in the vehicle-moving phase."
        )
        decision_log.append(
            "Rule 5 fired: no higher-priority condition matched, so the system selected VEHICLE_GREEN."
        )

    decision_log.append(
        f"Yellow transition note: the UI will briefly show {TRANSITION_YELLOW} for {yellow_duration} seconds before the final state."
    )

    return {
        "final_signal": final_signal,
        "transition_signal": TRANSITION_YELLOW,
        "transition_required": True,
        "yellow_duration": yellow_duration,
        "explanation": explanation,
        "decision_log": decision_log,
    }
