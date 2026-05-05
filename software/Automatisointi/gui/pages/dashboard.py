"""
Dashboard page for the Jaska control UI.
"""

import logging

from nicegui import ui

from gui.preview_data import preview_perception, preview_sensors
from robot_config import DEBUG_DASHBOARD
from state import get_perception, get_sensors, get_state

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG if DEBUG_DASHBOARD else logging.INFO)


def status_classes(state, perception) -> tuple[str, str]:
    if state.status == "ERROR":
        return "jc-status-error", "FAULT"
    if perception and perception.obstacle_front:
        return "jc-status-warn", "BLOCKED"
    if state.motion == "STOP":
        return "jc-status-info", "IDLE"
    return "jc-status-ok", "RUNNING"


def metric_card(title: str, subtitle: str, value: str):
    with ui.card().classes("jc-card jc-card-hover jc-grid-3"):
        ui.label(title).classes("jc-kpi-label text-sm uppercase tracking-wider")
        ui.label(value).classes("jc-kpi-value")
        ui.label(subtitle).classes("jc-card-subtitle text-sm")


def page():
    with ui.element("section").classes("jc-content-grid"):
        preview_chip = ui.label().classes("jc-chip w-fit jc-grid-12")

        with ui.card().classes("jc-card jc-grid-12"):
            ui.label("Designed for calm monitoring.").classes("jc-card-title text-2xl")
            ui.label(
                "Jaska now opens with a quieter overview: motion, safety and power are grouped like a device dashboard instead of an engineering console."
            ).classes("jc-card-subtitle text-base mb-5")
            with ui.element("div").classes("jc-content-grid"):
                with ui.element("div").classes("jc-grid-5"):
                    ui.label("System summary").classes("jc-kpi-label text-sm uppercase tracking-wider")
                    summary_title = ui.label("---").classes("jc-metric-value")
                    summary_copy = ui.label("---").classes("jc-card-subtitle text-sm leading-7")
                with ui.element("div").classes("jc-grid-7"):
                    with ui.element("div").classes("jc-data-list"):
                        summary_row_a = ui.label().classes("jc-data-row")
                        summary_row_b = ui.label().classes("jc-data-row")
                        summary_row_c = ui.label().classes("jc-data-row")

        control_value = ui.label("---")
        motion_value = ui.label("---")
        system_value = ui.label("---")
        distance_value = ui.label("---")

        with ui.card().classes("jc-card jc-card-hover jc-grid-3"):
            ui.label("Control mode").classes("jc-kpi-label text-sm uppercase tracking-wider")
            control_value.classes("jc-kpi-value")
            ui.label("Manual or autonomous command source").classes("jc-card-subtitle text-sm")

        with ui.card().classes("jc-card jc-card-hover jc-grid-3"):
            ui.label("Motion state").classes("jc-kpi-label text-sm uppercase tracking-wider")
            motion_value.classes("jc-kpi-value")
            ui.label("Current drive instruction").classes("jc-card-subtitle text-sm")

        with ui.card().classes("jc-card jc-card-hover jc-grid-3"):
            ui.label("System status").classes("jc-kpi-label text-sm uppercase tracking-wider")
            with ui.row().classes("items-center gap-3"):
                status_dot = ui.element("div").classes("jc-dot jc-status-info")
                system_value.classes("jc-kpi-value text-2xl")
            ui.label("Safety and obstacle summary").classes("jc-card-subtitle text-sm")

        with ui.card().classes("jc-card jc-card-hover jc-grid-3"):
            ui.label("Travelled distance").classes("jc-kpi-label text-sm uppercase tracking-wider")
            distance_value.classes("jc-kpi-value")
            ui.label("Integrated from measured velocity").classes("jc-card-subtitle text-sm")

        with ui.card().classes("jc-card jc-grid-8"):
            ui.label("Live telemetry").classes("jc-card-title text-xl")
            ui.label("At-a-glance values for motion and power.").classes("jc-card-subtitle text-sm mb-4")
            with ui.element("div").classes("jc-content-grid"):
                with ui.element("div").classes("jc-grid-4"):
                    ui.label("Linear speed").classes("jc-kpi-label text-sm uppercase tracking-wider")
                    velocity_value = ui.label("---").classes("jc-metric-value")
                with ui.element("div").classes("jc-grid-4"):
                    ui.label("Heading").classes("jc-kpi-label text-sm uppercase tracking-wider")
                    heading_value = ui.label("---").classes("jc-metric-value")
                with ui.element("div").classes("jc-grid-4"):
                    ui.label("Depth center").classes("jc-kpi-label text-sm uppercase tracking-wider")
                    center_depth_value = ui.label("---").classes("jc-metric-value")

            ui.separator().classes("my-4 opacity-20")
            with ui.element("div").classes("jc-data-list"):
                battery1_row = ui.label().classes("jc-data-row")
                battery2_row = ui.label().classes("jc-data-row")
                obstacle_row = ui.label().classes("jc-data-row")
                target_row = ui.label().classes("jc-data-row")

        with ui.card().classes("jc-card jc-grid-4"):
            ui.label("Mission profile").classes("jc-card-title text-xl")
            ui.label("Active targets and reset state.").classes("jc-card-subtitle text-sm mb-4")
            with ui.element("div").classes("jc-data-list"):
                target_distance_row = ui.label().classes("jc-data-row")
                start_distance_row = ui.label().classes("jc-data-row")
                reset_row = ui.label().classes("jc-data-row")
                estop_row = ui.label().classes("jc-data-row")

    def refresh():
        state = get_state()
        perception = get_perception()
        sensors = get_sensors()
        preview_mode = False

        if perception is None:
            perception = preview_perception()
            preview_mode = True
        if sensors is None:
            sensors = preview_sensors()
            preview_mode = True

        logger.debug("Dashboard refresh state=%s perception=%s sensors=%s", state, perception, sensors)

        preview_chip.text = (
            "Preview mode active: showing sample telemetry because no live hardware data is available."
            if preview_mode
            else "Live telemetry active: values are sourced from the current robot state."
        )
        preview_chip.classes(
            replace=f"jc-chip w-fit jc-grid-12 {'jc-status-warn' if preview_mode else 'jc-status-ok'}"
        )

        control_value.text = state.control_type
        motion_value.text = state.motion
        distance_value.text = f"{state.distance_travelled:.2f} m"

        status_class, status_text = status_classes(state, perception)
        system_value.text = status_text
        status_dot.classes(replace=f"jc-dot {status_class}")

        velocity_value.text = f"{perception.measured_velocity:.2f} m/s"
        heading_value.text = (
            f"{perception.heading:.1f} deg"
            if perception.heading is not None
            else "---"
        )
        battery1_text = (
            f"{perception.battery1:.2f} V" if perception.battery1 is not None else "---"
        )
        battery2_text = (
            f"{perception.battery2:.2f} V" if perception.battery2 is not None else "---"
        )
        obstacle_text = f"Front={perception.obstacle_front} | Near={perception.obstacle_near}"
        reset_state = "Pressed" if perception.reset_button else "Idle"
        estop_state = "Active" if perception.emmergency_stop else "Released"

        if sensors.cam_measured_depth_center is not None:
            center_depth_value.text = f"{sensors.cam_measured_depth_center}"
        else:
            center_depth_value.text = "---"

        summary_title.text = (
            "Ready to move"
            if state.status == "OK" and not perception.obstacle_front
            else "Attention required"
        )
        summary_copy.text = (
            "The robot is standing by with balanced battery packs, clear forward depth, and normal safety lines."
            if state.status == "OK" and not perception.obstacle_front
            else "One or more conditions are limiting motion. Review safety lines and obstacle depth before issuing movement."
        )
        summary_row_a.text = f"Forward depth corridor  |  {center_depth_value.text}"
        summary_row_b.text = f"Battery balance  |  {battery1_text} / {battery2_text}"
        summary_row_c.text = f"Heading and velocity  |  {heading_value.text} / {velocity_value.text}"

        battery1_row.text = f"Battery pack A  |  {battery1_text}"
        battery2_row.text = f"Battery pack B  |  {battery2_text}"
        obstacle_row.text = f"Obstacle logic  |  {obstacle_text}"
        target_row.text = f"Target distance  |  {state.target_distance:.2f} m"
        target_distance_row.text = f"Drive target  |  {state.target_distance:.2f} m"
        start_distance_row.text = f"Drive start marker  |  {state.start_distance:.2f} m"
        reset_row.text = f"Reset input  |  {reset_state}"
        estop_row.text = f"E-stop line  |  {estop_state}"

    refresh()
    ui.timer(0.2, refresh)
