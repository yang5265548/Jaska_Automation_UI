"""
Runtime configuration page.
"""

import json

from nicegui import ui

from robot_config import (
    ChangeableConfig,
    CONFIG_FILE,
    MAX_ANGULAR_SPEED,
    MAX_LINEAR_SPEED,
    reload_config,
)


def page():
    with ui.element("section").classes("jc-content-grid"):
        with ui.card().classes("jc-card jc-grid-7"):
            ui.label("Motion defaults").classes("jc-card-title text-xl")
            ui.label("These values are persisted to robot_config.json and reloaded at runtime.").classes(
                "jc-card-subtitle text-sm mb-5"
            )

            linear = ui.number(
                label="Default forward speed (m/s)",
                value=ChangeableConfig.DEFAULT_LINEAR_SPEED,
                min=0.0,
                max=MAX_LINEAR_SPEED,
                step=0.05,
                format="%.2f",
            ).classes("w-full")

            angular = ui.number(
                label="Default angular speed (rad/s)",
                value=ChangeableConfig.DEFAULT_ANGULAR_SPEED,
                min=0.0,
                max=MAX_ANGULAR_SPEED,
                step=0.05,
                format="%.2f",
            ).classes("w-full")

            backward = ui.number(
                label="Default backward speed (m/s)",
                value=ChangeableConfig.DEFAULT_LINEAR_SPEED_BACKWARD,
                min=-MAX_LINEAR_SPEED,
                max=0.0,
                step=0.05,
                format="%.2f",
            ).classes("w-full")

            def save():
                try:
                    config_data = {
                        "DEFAULT_LINEAR_SPEED": float(linear.value),
                        "DEFAULT_ANGULAR_SPEED": float(angular.value),
                        "DEFAULT_LINEAR_SPEED_BACKWARD": float(backward.value),
                    }
                    with open(CONFIG_FILE, "w") as config_file:
                        json.dump(config_data, config_file, indent=4)
                    reload_config()
                    ui.notify("Runtime configuration saved", color="positive")
                except Exception as exc:
                    ui.notify(f"Saving failed: {exc}", color="negative")

            with ui.row().classes("gap-3 mt-5"):
                ui.button("Save config", on_click=save).classes(
                    "jc-button jc-button-primary cursor-pointer"
                )

        with ui.card().classes("jc-card jc-grid-5"):
            ui.label("Current live values").classes("jc-card-title text-xl")
            ui.label("Useful when tuning motion without reopening the file.").classes(
                "jc-card-subtitle text-sm mb-4"
            )
            forward_label = ui.label().classes("jc-data-row")
            angular_label = ui.label().classes("jc-data-row")
            backward_label = ui.label().classes("jc-data-row")

    def refresh():
        forward_label.text = f"Forward default: {ChangeableConfig.DEFAULT_LINEAR_SPEED:.2f} m/s"
        angular_label.text = f"Angular default: {ChangeableConfig.DEFAULT_ANGULAR_SPEED:.2f} rad/s"
        backward_label.text = (
            f"Backward default: {ChangeableConfig.DEFAULT_LINEAR_SPEED_BACKWARD:.2f} m/s"
        )

    refresh()
    ui.timer(1.0, refresh)
