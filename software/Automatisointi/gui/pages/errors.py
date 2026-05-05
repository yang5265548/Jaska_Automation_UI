"""
Warnings and error stream page.
"""

import logging
from collections import deque

from nicegui import ui

ERROR_LOG = deque(maxlen=200)


class GuiLogHandler(logging.Handler):
    def emit(self, record):
        if record.levelno >= logging.WARNING:
            ERROR_LOG.append(self.format(record))


root_logger = logging.getLogger()
if not any(isinstance(handler, GuiLogHandler) for handler in root_logger.handlers):
    handler = GuiLogHandler()
    handler.setFormatter(
        logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s")
    )
    root_logger.addHandler(handler)


def page():
    with ui.element("section").classes("jc-content-grid"):
        with ui.card().classes("jc-card jc-grid-12"):
            ui.label("Operational log stream").classes("jc-card-title text-xl")
            ui.label("Warnings and errors are mirrored here from Python logging.").classes(
                "jc-card-subtitle text-sm mb-4"
            )

            with ui.row().classes("gap-3 mb-5"):
                ui.button("Clear stream", on_click=lambda: clear_logs()).classes(
                    "jc-button jc-button-accent cursor-pointer"
                )
                ui.label("Auto refresh every second").classes("jc-chip")

            log_column = ui.column().classes("w-full gap-2")

    def refresh():
        log_column.clear()
        if not ERROR_LOG:
            with log_column:
                ui.label("No warnings or errors captured yet.").classes("jc-muted text-sm")
            return

        with log_column:
            for message in reversed(ERROR_LOG):
                message_classes = "jc-log-item"
                if "[ERROR]" in message:
                    message_classes += " error"
                else:
                    message_classes += " warn"
                ui.label(message).classes(message_classes)

    def clear_logs():
        ERROR_LOG.clear()
        refresh()

    refresh()
    ui.timer(1.0, refresh)
