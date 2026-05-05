"""
Control page for manual and autonomous movement commands.
"""

import logging

from nicegui import ui

import decision
from state import get_perception, get_state, update_state

logger = logging.getLogger(__name__)


def control_button(label: str, start_fn):
    button = ui.button(label).classes("jc-button jc-button-primary w-36 cursor-pointer")

    def safe_start():
        state = get_state()
        if state.control_type == "MAN":
            start_fn()
        else:
            logger.debug("Ignored manual command because control mode is not MAN")

    button.on("pointerdown", lambda _: safe_start())
    button.on("pointerup", lambda _: decision.gui_request_stop())
    button.on("pointerleave", lambda _: decision.gui_request_stop())
    button.on("pointercancel", lambda _: decision.gui_request_stop())
    return button


def page():
    with ui.element("section").classes("jc-content-grid"):
        with ui.card().classes("jc-card jc-grid-5"):
            ui.label("Drive mode").classes("jc-card-title text-xl")
            ui.label("Switch between manual steering and autonomous distance drive.").classes(
                "jc-card-subtitle text-sm mb-4"
            )

            def on_mode_change(event):
                if event.value:
                    decision.gui_set_manual()
                else:
                    decision.gui_set_auto()

            mode_switch = ui.switch(
                text="Manual mode",
                value=(get_state().control_type == "MAN"),
                on_change=on_mode_change,
            ).classes("mb-4")

            mode_chip = ui.label().classes("jc-chip w-fit")
            state_line = ui.label().classes("jc-muted text-sm mt-4")
            velocity_line = ui.label().classes("jc-muted text-sm")

        with ui.card().classes("jc-card jc-grid-7"):
            ui.label("Distance mission").classes("jc-card-title text-xl")
            ui.label("Queue a straight autonomous drive with live completion feedback.").classes(
                "jc-card-subtitle text-sm mb-4"
            )
            target_input = ui.input(
                label="Target distance (m)",
                placeholder="2.5",
            ).props("type=number").classes("w-56")

            def start_drive_distance():
                try:
                    target = float(target_input.value)
                except (ValueError, TypeError):
                    ui.notify("Enter a valid target distance", color="warning")
                    return
                state = get_state()
                update_state(
                    motion="DRIVE_DISTANCE",
                    target_distance=target,
                    start_distance=state.distance_travelled,
                )

            def stop_drive_distance():
                state = get_state()
                update_state(
                    motion="STOP",
                    start_distance=state.distance_travelled,
                    target_distance=state.target_distance,
                )

            def reset_distance():
                update_state(distance_travelled=0.0, start_distance=0.0, target_distance=0.0)

            with ui.row().classes("gap-3 mt-4"):
                ui.button("Start run", on_click=start_drive_distance).classes(
                    "jc-button jc-button-primary cursor-pointer"
                )
                ui.button("Stop run", on_click=stop_drive_distance).classes(
                    "jc-button jc-button-danger cursor-pointer"
                )
                ui.button("Reset distance", on_click=reset_distance).classes(
                    "jc-button cursor-pointer"
                )

            progress_bar = ui.linear_progress(value=0.0).classes("w-full mt-5")
            progress_label = ui.label().classes("jc-muted text-sm mt-3")
            target_label = ui.label().classes("jc-chip w-fit mt-2")

        manual_container = ui.card().classes("jc-card jc-grid-7")
        with manual_container:
            ui.label("Manual drive pad").classes("jc-card-title text-xl")
            ui.label("Hold a direction button to move. Releasing sends stop.").classes(
                "jc-card-subtitle text-sm mb-4"
            )
            with ui.element("div").classes("jc-control-pad"):
                control_button("Forward", decision.gui_man_forward)
                with ui.element("div").classes("jc-manual-row"):
                    control_button("Left", decision.gui_man_left)
                    control_button("Right", decision.gui_man_right)
                control_button("Backward", decision.gui_man_backward)
                ui.button(
                    "Reset odometry",
                    on_click=lambda: update_state(distance_travelled=0.0),
                ).classes("jc-button cursor-pointer w-40")

        with ui.card().classes("jc-card jc-grid-5"):
            ui.label("Safety monitor").classes("jc-card-title text-xl")
            ui.label("Obstacle logic and button lines visible during motion.").classes(
                "jc-card-subtitle text-sm mb-4"
            )
            safety_summary = ui.label().classes("jc-chip w-fit")
            reset_label = ui.label().classes("jc-muted text-sm mt-4")
            velocity_status = ui.label().classes("jc-muted text-sm")
            distance_status = ui.label().classes("jc-muted text-sm")

    def refresh():
        state = get_state()
        perception = get_perception()

        mode_switch.value = state.control_type == "MAN"
        mode_chip.text = f"Mode: {state.control_type}"
        state_line.text = f"Motion state: {state.motion}"
        velocity_line.text = (
            f"Measured velocity: {perception.measured_velocity:.2f} m/s"
            if perception and perception.measured_velocity is not None
            else "Measured velocity: ---"
        )

        manual_container.visible = state.control_type == "MAN"

        if state.target_distance and state.target_distance > 0:
            progress = max(0.0, min(state.distance_travelled / state.target_distance, 1.0))
        else:
            progress = 0.0
        progress_bar.value = progress
        progress_label.text = (
            f"Travelled {state.distance_travelled:.2f} m of {state.target_distance:.2f} m"
        )
        target_label.text = f"Start marker: {state.start_distance:.2f} m"

        if perception:
            if perception.obstacle_front:
                safety_summary.text = "Obstacle front: stop zone"
                safety_summary.classes(replace="jc-chip w-fit jc-status-error")
            elif perception.obstacle_near:
                safety_summary.text = "Obstacle near: reduced speed zone"
                safety_summary.classes(replace="jc-chip w-fit jc-status-warn")
            else:
                safety_summary.text = "Path clear"
                safety_summary.classes(replace="jc-chip w-fit jc-status-ok")

            reset_label.text = f"Reset button: {'Pressed' if perception.reset_button else 'Idle'}"
            velocity_status.text = f"Heading: {perception.heading}"
            distance_status.text = f"E-stop line: {'Active' if perception.emmergency_stop else 'Released'}"
        else:
            safety_summary.text = "No perception data"
            safety_summary.classes(replace="jc-chip w-fit jc-status-info")
            reset_label.text = "Reset button: ---"
            velocity_status.text = "Heading: ---"
            distance_status.text = "E-stop line: ---"

    refresh()
    ui.timer(0.2, refresh)
