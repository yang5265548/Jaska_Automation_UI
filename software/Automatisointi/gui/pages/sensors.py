"""
Sensor telemetry page with depth, radar, IMU and IO visualizations.
"""

import math

from nicegui import ui

from gui.preview_data import preview_sensors
from state import get_sensors


def depth_to_distance(value) -> float | None:
    if value in (None, "nan"):
        return None
    if value == "inf":
        return 2000.0
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def depth_to_height(value) -> float:
    distance = depth_to_distance(value)
    if distance is None:
        return 100.0
    normalized = max(0.0, min(distance / 2000.0, 1.0))
    return max(8.0, normalized * 100.0)


def radar_svg(depths: dict[str, float | None]) -> str:
    def point(angle_deg: float, distance: float | None) -> tuple[float, float]:
        radius = 110 if distance is None else max(18.0, min(distance / 2000.0, 1.0) * 110.0)
        angle = math.radians(angle_deg)
        x = 140 + radius * math.sin(angle)
        y = 140 - radius * math.cos(angle)
        return x, y

    left = point(-35, depths["left"])
    center = point(0, depths["center"])
    right = point(35, depths["right"])

    polygon = f"{left[0]:.1f},{left[1]:.1f} {center[0]:.1f},{center[1]:.1f} {right[0]:.1f},{right[1]:.1f}"

    return f"""
    <svg viewBox="0 0 280 220" width="100%" height="100%" aria-label="Depth radar view">
      <defs>
        <linearGradient id="radarFill" x1="0%" x2="0%" y1="0%" y2="100%">
          <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.65" />
          <stop offset="100%" stop-color="#f97316" stop-opacity="0.25" />
        </linearGradient>
      </defs>
      <path d="M30 190 A110 110 0 0 1 250 190" fill="none" stroke="rgba(148,163,184,0.28)" stroke-width="1.2" />
      <path d="M55 190 A85 85 0 0 1 225 190" fill="none" stroke="rgba(148,163,184,0.18)" stroke-width="1.2" />
      <path d="M80 190 A60 60 0 0 1 200 190" fill="none" stroke="rgba(148,163,184,0.12)" stroke-width="1.2" />
      <line x1="140" y1="190" x2="140" y2="30" stroke="rgba(148,163,184,0.18)" stroke-width="1.2" />
      <line x1="140" y1="190" x2="75" y2="55" stroke="rgba(148,163,184,0.14)" stroke-width="1.2" />
      <line x1="140" y1="190" x2="205" y2="55" stroke="rgba(148,163,184,0.14)" stroke-width="1.2" />
      <polygon points="140,190 {polygon}" fill="url(#radarFill)" stroke="#38bdf8" stroke-width="2" />
      <circle cx="{left[0]:.1f}" cy="{left[1]:.1f}" r="5" fill="#38bdf8" />
      <circle cx="{center[0]:.1f}" cy="{center[1]:.1f}" r="5" fill="#f97316" />
      <circle cx="{right[0]:.1f}" cy="{right[1]:.1f}" r="5" fill="#38bdf8" />
      <text x="140" y="208" text-anchor="middle" fill="#8aa0ba" font-size="12">front sector depth</text>
    </svg>
    """


def io_state_class(value: int) -> str:
    return "jc-status-ok" if value == 1 else "jc-status-warn"


def page():
    with ui.element("section").classes("jc-content-grid"):
        preview_chip = ui.label().classes("jc-chip w-fit jc-grid-12")

        with ui.card().classes("jc-card jc-grid-12"):
            ui.label("Sensor surfaces, not raw engineering clutter.").classes("jc-card-title text-2xl")
            ui.label(
                "Depth, attitude and IO are presented like product features: clear sectors, spatial projection and compact status blocks."
            ).classes("jc-card-subtitle text-base mb-5")
            with ui.element("div").classes("jc-content-grid"):
                with ui.element("div").classes("jc-grid-4"):
                    ui.label("Forward scene").classes("jc-kpi-label text-sm uppercase tracking-wider")
                    hero_depth = ui.label("---").classes("jc-metric-value")
                    hero_depth_note = ui.label("---").classes("jc-card-subtitle text-sm")
                with ui.element("div").classes("jc-grid-4"):
                    ui.label("Attitude").classes("jc-kpi-label text-sm uppercase tracking-wider")
                    hero_heading = ui.label("---").classes("jc-metric-value")
                    hero_heading_note = ui.label("---").classes("jc-card-subtitle text-sm")
                with ui.element("div").classes("jc-grid-4"):
                    ui.label("I/O health").classes("jc-kpi-label text-sm uppercase tracking-wider")
                    hero_io = ui.label("---").classes("jc-metric-value")
                    hero_io_note = ui.label("---").classes("jc-card-subtitle text-sm")

        with ui.card().classes("jc-card jc-grid-7"):
            ui.label("Depth sectors").classes("jc-card-title text-xl")
            ui.label("Three front-facing depth channels mapped into the current obstacle logic.").classes(
                "jc-card-subtitle text-sm mb-4"
            )

            with ui.element("div").classes("jc-depth-grid"):
                depth_cards = {}
                for key, label in (("left", "Port"), ("center", "Center"), ("right", "Starboard")):
                    with ui.element("div").classes("jc-depth-card"):
                        ui.label(label).classes("jc-kpi-label text-sm uppercase tracking-wider")
                        value_label = ui.label("---").classes("jc-metric-value text-2xl")
                        with ui.element("div").classes("jc-depth-bar mt-4"):
                            fill = ui.element("div").classes("jc-depth-fill")
                        depth_cards[key] = (value_label, fill)

        with ui.card().classes("jc-card jc-grid-5"):
            ui.label("Radar projection").classes("jc-card-title text-xl")
            ui.label("Top-down sector visualization from the three depth channels.").classes(
                "jc-card-subtitle text-sm mb-4"
            )
            with ui.element("div").classes("jc-radar-wrap"):
                radar = ui.html("", sanitize=False)

        with ui.card().classes("jc-card jc-grid-6"):
            ui.label("IMU attitude").classes("jc-card-title text-xl")
            ui.label("Roll, pitch and yaw values currently available from the telemetry API.").classes(
                "jc-card-subtitle text-sm mb-4"
            )
            imu_roll = ui.label().classes("jc-data-row")
            imu_pitch = ui.label().classes("jc-data-row")
            imu_yaw = ui.label().classes("jc-data-row")

        with ui.card().classes("jc-card jc-grid-6"):
            ui.label("Digital IO").classes("jc-card-title text-xl")
            ui.label("Discrete lines used by emergency stop and reset logic.").classes(
                "jc-card-subtitle text-sm mb-4"
            )
            with ui.element("div").classes("jc-io-grid"):
                io_labels = {}
                for index in range(1, 6):
                    with ui.element("div").classes("jc-io-card"):
                        ui.label(f"IO{index}").classes("jc-kpi-label text-sm uppercase tracking-wider")
                        io_labels[index] = ui.label("---").classes("jc-metric-value text-2xl")

    def refresh():
        sensors = get_sensors()
        preview_mode = False
        if sensors is None:
            sensors = preview_sensors()
            preview_mode = True

        preview_chip.text = (
            "Preview mode active: showing sample sensor values for layout review."
            if preview_mode
            else "Live sensor telemetry active."
        )
        preview_chip.classes(
            replace=f"jc-chip w-fit jc-grid-12 {'jc-status-warn' if preview_mode else 'jc-status-ok'}"
        )

        depths = {
            "left": sensors.cam_measured_depth_left,
            "center": sensors.cam_measured_depth_center,
            "right": sensors.cam_measured_depth_right,
        }

        hero_depth.text = (
            f"{depths['center']}"
            if depths["center"] not in (None, "inf")
            else "Open"
        )
        hero_depth_note.text = "Center channel depth used by obstacle logic."
        hero_heading.text = f"{sensors.IMU_heading_z} deg"
        hero_heading_note.text = "Yaw value from current IMU feed."
        active_ios = sum(
            int(value == 1)
            for value in (
                sensors.IO_data_1,
                sensors.IO_data_2,
                sensors.IO_data_3,
                sensors.IO_data_4,
                sensors.IO_data_5,
            )
        )
        hero_io.text = f"{active_ios}/5"
        hero_io_note.text = "Digital lines currently high."

        for key, (value_label, fill) in depth_cards.items():
            value = depths[key]
            value_label.text = str(value)
            fill.style(f"height: {depth_to_height(value):.1f}%;")

        radar.content = radar_svg(
            {
                "left": depth_to_distance(depths["left"]),
                "center": depth_to_distance(depths["center"]),
                "right": depth_to_distance(depths["right"]),
            }
        )

        imu_roll.text = f"Roll: {sensors.IMU_heading_x}"
        imu_pitch.text = f"Pitch: {sensors.IMU_heading_y}"
        imu_yaw.text = f"Yaw: {sensors.IMU_heading_z}"

        io_values = {
            1: sensors.IO_data_1,
            2: sensors.IO_data_2,
            3: sensors.IO_data_3,
            4: sensors.IO_data_4,
            5: sensors.IO_data_5,
        }
        for index, label in io_labels.items():
            value = io_values[index]
            label.text = str(value)
            label.classes(replace=f"jc-metric-value text-2xl {io_state_class(value)}")

    refresh()
    ui.timer(0.2, refresh)
