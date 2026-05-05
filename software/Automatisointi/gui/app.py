"""
gui/app.py

Robotin NiceGUI-käyttöliittymän rakenne ja globaali teema.
"""

import logging
from datetime import datetime

from nicegui import app, ui

from control import stop_all_motors
from robot_config import DEBUG_APP
from state import request_stop, update_state

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG if DEBUG_APP else logging.INFO)


GLOBAL_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

:root {
  --jc-bg: #f5f5f7;
  --jc-panel: rgba(255, 255, 255, 0.72);
  --jc-panel-strong: rgba(255, 255, 255, 0.84);
  --jc-panel-soft: rgba(255, 255, 255, 0.58);
  --jc-border: rgba(15, 23, 42, 0.07);
  --jc-text: #111827;
  --jc-muted: #6b7280;
  --jc-primary: #111827;
  --jc-accent: #0071e3;
  --jc-success: #16a34a;
  --jc-warning: #d97706;
  --jc-danger: #dc2626;
  --jc-shadow: 0 18px 50px rgba(15, 23, 42, 0.08);
}

body {
  font-family: 'Inter', sans-serif;
  color: var(--jc-text);
  background:
    radial-gradient(circle at top left, rgba(125, 211, 252, 0.18), transparent 22%),
    radial-gradient(circle at top right, rgba(191, 219, 254, 0.28), transparent 20%),
    radial-gradient(circle at 50% 100%, rgba(255, 255, 255, 0.92), rgba(245, 245, 247, 0.96)),
    linear-gradient(180deg, #fbfbfd 0%, #f5f5f7 100%);
}

.jc-app {
  min-height: 100vh;
  color: var(--jc-text);
}

.jc-shell {
  display: grid;
  grid-template-columns: 280px minmax(0, 1fr);
  gap: 24px;
  padding: 24px;
  min-height: 100vh;
}

.jc-sidebar,
.jc-card,
.jc-hero,
.jc-banner {
  background: var(--jc-panel);
  backdrop-filter: blur(28px) saturate(180%);
  -webkit-backdrop-filter: blur(28px) saturate(180%);
  border: 1px solid var(--jc-border);
  box-shadow: var(--jc-shadow);
}

.jc-sidebar {
  border-radius: 32px;
  padding: 24px;
  position: sticky;
  top: 24px;
  height: calc(100vh - 48px);
  background: rgba(255, 255, 255, 0.6);
}

.jc-main {
  display: flex;
  flex-direction: column;
  gap: 20px;
  min-width: 0;
}

.jc-topbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
}

.jc-hero {
  border-radius: 36px;
  padding: 34px;
  background:
    radial-gradient(circle at top left, rgba(255, 255, 255, 0.75), rgba(255, 255, 255, 0.15) 38%),
    linear-gradient(135deg, rgba(255, 255, 255, 0.78), rgba(241, 245, 249, 0.64)),
    var(--jc-panel-strong);
}

.jc-hero-title,
.jc-section-title,
.jc-card-title,
.jc-brand-title {
  font-family: 'Inter', sans-serif;
}

.jc-hero-title {
  font-size: clamp(2rem, 4vw, 3.25rem);
  font-weight: 700;
  letter-spacing: -0.04em;
  line-height: 1.02;
}

.jc-hero-subtitle,
.jc-card-subtitle,
.jc-kpi-label,
.jc-muted {
  color: var(--jc-muted);
}

.jc-hero-subtitle {
  max-width: 56rem;
  font-size: 1.02rem;
  line-height: 1.6;
}

.jc-content-grid {
  display: grid;
  grid-template-columns: repeat(12, minmax(0, 1fr));
  gap: 20px;
}

.jc-card {
  border-radius: 28px;
  padding: 24px;
  min-width: 0;
}

.jc-card-hover {
  transition: transform 240ms cubic-bezier(.22,1,.36,1), border-color 240ms ease, box-shadow 240ms ease, background-color 240ms ease;
}

.jc-card-hover:hover {
  transform: translateY(-3px);
  border-color: rgba(15, 23, 42, 0.1);
  box-shadow: 0 24px 60px rgba(15, 23, 42, 0.1);
  background: rgba(255, 255, 255, 0.82);
}

.jc-grid-3 { grid-column: span 3; }
.jc-grid-4 { grid-column: span 4; }
.jc-grid-5 { grid-column: span 5; }
.jc-grid-6 { grid-column: span 6; }
.jc-grid-7 { grid-column: span 7; }
.jc-grid-8 { grid-column: span 8; }
.jc-grid-12 { grid-column: span 12; }

.jc-nav-link {
  display: flex;
  align-items: center;
  justify-content: space-between;
  width: 100%;
  padding: 13px 15px;
  border-radius: 18px;
  color: var(--jc-text);
  text-decoration: none;
  transition: background-color 180ms ease, border-color 180ms ease, color 180ms ease;
  border: 1px solid transparent;
}

.jc-nav-link:hover,
.jc-nav-link:focus-visible {
  background: rgba(255, 255, 255, 0.66);
  border-color: rgba(15, 23, 42, 0.08);
}

.jc-nav-link.active {
  background: rgba(255, 255, 255, 0.82);
  border-color: rgba(15, 23, 42, 0.08);
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.9);
}

.jc-kpi-value,
.jc-metric-value {
  font-family: 'Inter', sans-serif;
  font-size: clamp(1.7rem, 2vw, 2.3rem);
  font-weight: 700;
  letter-spacing: -0.03em;
}

.jc-chip {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  border-radius: 999px;
  padding: 7px 12px;
  border: 1px solid var(--jc-border);
  background: rgba(255, 255, 255, 0.76);
  font-size: 0.82rem;
}

.jc-dot {
  width: 10px;
  height: 10px;
  border-radius: 999px;
  box-shadow: 0 0 12px currentColor;
}

.jc-status-ok { color: var(--jc-success); }
.jc-status-warn { color: var(--jc-warning); }
.jc-status-error { color: var(--jc-danger); }
.jc-status-info { color: var(--jc-primary); }

.jc-button {
  border-radius: 999px;
  padding: 11px 18px;
  font-weight: 600;
  letter-spacing: 0.01em;
  text-transform: none;
  box-shadow: none;
}

.jc-button-primary {
  background: linear-gradient(180deg, #0a84ff, #0071e3);
  color: white;
}

.jc-button-accent {
  background: linear-gradient(180deg, #1f2937, #111827);
  color: white;
}

.jc-button-danger {
  background: linear-gradient(180deg, #ef4444, #dc2626);
  color: white;
}

.jc-data-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.jc-data-row {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  padding: 12px 14px;
  border-radius: 18px;
  background: rgba(255, 255, 255, 0.68);
  border: 1px solid rgba(15, 23, 42, 0.05);
}

.jc-depth-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 14px;
}

.jc-depth-card {
  border-radius: 24px;
  padding: 16px;
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.78), rgba(248, 250, 252, 0.96));
  border: 1px solid rgba(15, 23, 42, 0.05);
}

.jc-depth-bar {
  width: 100%;
  height: 180px;
  border-radius: 18px;
  background: linear-gradient(180deg, rgba(191, 219, 254, 0.28), rgba(255, 255, 255, 0.92));
  overflow: hidden;
  position: relative;
}

.jc-depth-fill {
  position: absolute;
  left: 0;
  right: 0;
  bottom: 0;
  border-radius: 18px 18px 0 0;
  background: linear-gradient(180deg, #60a5fa, #0a84ff);
  transition: height 220ms ease;
}

.jc-control-pad {
  display: grid;
  gap: 12px;
  justify-items: center;
}

.jc-manual-row {
  display: flex;
  gap: 12px;
}

.jc-radar-wrap {
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 12px;
}

.jc-io-grid {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 12px;
}

.jc-io-card {
  border-radius: 20px;
  padding: 14px;
  text-align: center;
  background: rgba(255, 255, 255, 0.72);
  border: 1px solid rgba(15, 23, 42, 0.05);
}

.jc-log-item {
  padding: 12px 14px;
  border-radius: 18px;
  border: 1px solid rgba(15, 23, 42, 0.06);
  background: rgba(255, 255, 255, 0.7);
  font-family: 'Inter', sans-serif;
  font-size: 0.84rem;
  white-space: pre-wrap;
}

.jc-log-item.error {
  border-color: rgba(239, 68, 68, 0.14);
  background: rgba(254, 242, 242, 0.9);
}

.jc-log-item.warn {
  border-color: rgba(245, 158, 11, 0.15);
  background: rgba(255, 251, 235, 0.92);
}

@media (max-width: 1100px) {
  .jc-shell {
    grid-template-columns: 1fr;
  }

  .jc-sidebar {
    position: static;
    height: auto;
  }

  .jc-grid-3,
  .jc-grid-4,
  .jc-grid-5,
  .jc-grid-6,
  .jc-grid-7,
  .jc-grid-8 {
    grid-column: span 12;
  }
}

@media (max-width: 720px) {
  .jc-shell {
    padding: 12px;
    gap: 12px;
  }

  .jc-hero,
  .jc-card,
  .jc-sidebar {
    border-radius: 24px;
    padding: 16px;
  }

  .jc-depth-grid,
  .jc-io-grid {
    grid-template-columns: 1fr;
  }

  .jc-topbar {
    flex-direction: column;
    align-items: flex-start;
  }
}
"""


NAV_ITEMS = [
    ("/", "Overview", "Live system overview"),
    ("/control", "Drive", "Manual and autonomous control"),
    ("/sensors", "Sensors", "Depth, IMU and IO surfaces"),
    ("/config", "Config", "Runtime motion tuning"),
    ("/errors", "Alerts", "Warnings and fault stream"),
]


def render_frame(title: str, subtitle: str, active_path: str, content_builder) -> None:
    ui.add_head_html(f"<style>{GLOBAL_CSS}</style>")

    with ui.element("div").classes("jc-app"):
        with ui.element("div").classes("jc-shell"):
            with ui.element("aside").classes("jc-sidebar"):
                ui.label("JASKA CONTROL").classes("jc-brand-title text-xl font-bold")
                ui.label("Industrial robot console").classes("jc-muted text-sm mb-6")

                with ui.column().classes("w-full gap-2"):
                    for path, nav_title, nav_desc in NAV_ITEMS:
                        classes = "jc-nav-link active" if path == active_path else "jc-nav-link"
                        with ui.element("a").props(f"href={path}").classes(classes):
                            with ui.column().classes("gap-0"):
                                ui.label(nav_title).classes("font-semibold")
                                ui.label(nav_desc).classes("jc-muted text-xs")
                            if path == active_path:
                                ui.label("LIVE").classes("jc-chip jc-status-info")

                ui.separator().classes("my-4 opacity-20")

                clock = ui.label().classes("jc-chip w-fit")

                def update_clock() -> None:
                    clock.text = datetime.now().strftime("%d.%m.%Y  %H:%M:%S")

                update_clock()
                ui.timer(1.0, update_clock)

                with ui.column().classes("w-full gap-3 mt-4"):
                    ui.button(
                        "Emergency Stop",
                        on_click=emergency_stop,
                    ).classes("jc-button jc-button-danger w-full cursor-pointer")
                    ui.button(
                        "Reset Robot",
                        on_click=reset_dialog,
                    ).classes("jc-button jc-button-primary w-full cursor-pointer")
                    ui.button(
                        "Stop Program",
                        on_click=stop_dialog,
                    ).classes("jc-button jc-button-accent w-full cursor-pointer")

            with ui.element("main").classes("jc-main"):
                with ui.element("div").classes("jc-topbar"):
                    with ui.element("div").classes("jc-hero flex-1"):
                        ui.label(title).classes("jc-hero-title")
                        ui.label(subtitle).classes("jc-hero-subtitle mt-2 text-base")
                        ui.label("Quiet glass surfaces. Clear motion state. Preview-friendly local workflow.").classes(
                            "jc-muted text-sm mt-4"
                        )

                content_builder()


def emergency_stop() -> None:
    update_state(status="ERROR", motion="STOP", error_source="GUI_ESTOP")
    ui.notify("Emergency stop activated", color="negative")
    logger.warning("Emergency stop pressed from GUI")


def stop_dialog() -> None:
    with ui.dialog() as dialog, ui.card().classes("jc-card"):
        ui.label("Stop the GUI process?").classes("jc-card-title text-lg")
        with ui.row().classes("gap-3 mt-4"):
            ui.button(
                "Confirm",
                on_click=lambda: stop_program(dialog),
            ).classes("jc-button jc-button-accent cursor-pointer")
            ui.button("Cancel", on_click=dialog.close).classes("jc-button cursor-pointer")
    dialog.open()


def reset_dialog() -> None:
    with ui.dialog() as dialog, ui.card().classes("jc-card"):
        ui.label("Reset robot state to manual stop?").classes("jc-card-title text-lg")
        with ui.row().classes("gap-3 mt-4"):
            ui.button(
                "Confirm",
                on_click=lambda: reset_robot(dialog),
            ).classes("jc-button jc-button-primary cursor-pointer")
            ui.button("Cancel", on_click=dialog.close).classes("jc-button cursor-pointer")
    dialog.open()


def stop_program(dialog) -> None:
    request_stop()
    logger.info("Program stop requested")
    dialog.close()
    ui.notify("Program shutdown requested", color="warning")
    app.shutdown()


def reset_robot(dialog) -> None:
    update_state(status="OK", error_source=None, control_type="MAN", motion="STOP")
    logger.info("Robot reset requested")
    dialog.close()
    ui.notify("Robot state reset", color="positive")


def start_gui() -> None:
    @ui.page("/")
    def dashboard_page():
        from .pages.dashboard import page

        render_frame("Live dashboard", "Power, state, motion and safety telemetry.", "/", page)

    @ui.page("/control")
    def control_page():
        from .pages.control import page

        render_frame("Motion control", "Manual drive pad and autonomous distance mode.", "/control", page)

    @ui.page("/sensors")
    def sensors_page():
        from .pages.sensors import page

        render_frame("Sensor telemetry", "Depth sectors, radar view, IMU and IO channels.", "/sensors", page)

    @ui.page("/config")
    def config_page():
        from .pages.config import page

        render_frame("Runtime config", "Tune motion defaults without touching core logic.", "/config", page)

    @ui.page("/errors")
    def errors_page():
        from .pages.errors import page

        render_frame("Alerts and warnings", "Operational events streamed from the logging bus.", "/errors", page)

    logger.info("Starting GUI on http://localhost:8080")
    ui.run(title="JASKA Control", port=8080, reload=False)
    logger.info("GUI stopped. Stopping all motors.")
    stop_all_motors()
