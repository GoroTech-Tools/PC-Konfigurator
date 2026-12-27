from __future__ import annotations

import logging
import queue
import threading
from typing import Callable

from ui.theme import get_status_color


class ExecutionRunController:
    """Kapselt Fortschritts-/Schrittanzeige und Live-Log für Ausführungen."""

    def __init__(
        self,
        run_on_ui: Callable[[Callable[[], None]], None],
        state_label,
        progress_bar,
        steps_label,
        status_textbox,
        schedule_poll: Callable[[int, Callable[[], None]], None] | None = None,
    ) -> None:
        self.run_on_ui = run_on_ui
        self.state_label = state_label
        self.progress_bar = progress_bar
        self.steps_label = steps_label
        self.status_textbox = status_textbox
        self.schedule_poll = schedule_poll

        self.steps: list[str] = []
        self.step_index = -1
        self.log_buffer: list[str] = []
        self._status_lock = threading.Lock()
        self._pending_status: queue.SimpleQueue[str] = queue.SimpleQueue()
        self._poll_generation = 0
        self._log_handler: logging.Handler | None = None
        self._state_kind = "info"
        self._state_text = "Bereit"

    @staticmethod
    def _steps_for_mode(mode: str) -> list[str]:
        if mode == "office":
            return [
                "Datei-Vorlagen zurücksetzen",
                "Datei-Vorlagen synchronisieren",
                "Schriften installieren",
                "Edge-Profile wiederherstellen",
                "Office konfigurieren",
                "Edge-Profile und E-Mail-Signaturen aktualisieren",
                "Abschluss",
            ]
        return [
            "System-Check",
            "Datei-Vorlagen zurücksetzen",
            "Datei-Vorlagen synchronisieren",
            "Schriften installieren",
            "Edge-Profile wiederherstellen",
            "Office konfigurieren",
            "Templates verarbeiten",
            "Edge-Profile und E-Mail-Signaturen aktualisieren",
            "Abschluss",
        ]

    def _render_steps(self) -> None:
        lines = []
        for idx, label in enumerate(self.steps):
            mark = "☑" if idx <= self.step_index else "☐"
            lines.append(f"{mark} {label}")
        text = "\n".join(lines) if lines else "☐ Bereit"
        self.steps_label.configure(text=text)

    def _set_state(self, kind: str, text: str) -> None:
        self._state_kind = kind
        self._state_text = text
        color = get_status_color(kind)
        self.state_label.configure(text=text, text_color=color)

    def rebind_widgets(self, state_label, progress_bar, steps_label, status_textbox) -> None:
        self.state_label = state_label
        self.progress_bar = progress_bar
        self.steps_label = steps_label
        self.status_textbox = status_textbox
        with self._status_lock:
            entries = list(self.log_buffer)
            self._pending_status = queue.SimpleQueue()
        self._setup_status_tags()
        if entries:
            self.status_textbox.delete("0.0", "end")
            for text in entries:
                self.status_textbox.insert("end", text, self._classify_status_tag(text))
            self.status_textbox.see("end")
        self._render_steps()
        progress = (self.step_index + 1) / len(self.steps) if self.steps else 0
        self.progress_bar.set(progress)
        self._set_state(self._state_kind, self._state_text)

    def _setup_status_tags(self) -> None:
        """Definiert semantische Text-Tags für Live-Statusausgaben."""
        try:
            self.status_textbox.tag_config("status_info", foreground=get_status_color("info")[0])
            self.status_textbox.tag_config("status_success", foreground=get_status_color("success")[0])
            self.status_textbox.tag_config("status_warning", foreground=get_status_color("warning")[0])
            self.status_textbox.tag_config("status_error", foreground=get_status_color("error")[0])
        except Exception:
            pass

    @staticmethod
    def _classify_status_tag(text: str) -> str:
        upper = text.upper()
        if any(token in upper for token in ("FEHLER", "ERROR", "❌", "ABBRUCH")):
            return "status_error"
        if any(token in upper for token in ("WARN", "⚠", "HINWEIS")):
            return "status_warning"
        if any(token in upper for token in ("OK", "ERFOLG", "✅", "FERTIG", "ABGESCHLOSSEN")):
            return "status_success"
        return "status_info"

    def preview(self, mode: str = "full") -> None:
        self.steps = self._steps_for_mode(mode)
        self.step_index = -1

        def _update() -> None:
            self._setup_status_tags()
            self._render_steps()
            self.progress_bar.set(0)

        self.run_on_ui(_update)

    def reset(self, mode: str, title: str) -> None:
        self.steps = self._steps_for_mode(mode)
        self.step_index = -1
        with self._status_lock:
            self.log_buffer = [title]
            self._pending_status = queue.SimpleQueue()
        self._poll_generation += 1
        generation = self._poll_generation

        def _update() -> None:
            self._setup_status_tags()
            self.status_textbox.delete("0.0", "end")
            self.status_textbox.insert("0.0", title)
            self.progress_bar.set(0)
            self._render_steps()
            self._set_state("info", "Läuft ...")
            if self.schedule_poll:
                self.schedule_poll(100, lambda: self._poll_status(generation))

        self.run_on_ui(_update)

    def append_status(self, text: str) -> None:
        with self._status_lock:
            self.log_buffer.append(text)
            self._pending_status.put(text)

        if self.schedule_poll is None:
            self.run_on_ui(self._drain_status)

    def _drain_status(self) -> None:
        while True:
            try:
                text = self._pending_status.get_nowait()
            except queue.Empty:
                return
            tag = self._classify_status_tag(text)
            self.status_textbox.insert("end", text, tag)
            self.status_textbox.see("end")

    def _poll_status(self, generation: int) -> None:
        if generation != self._poll_generation:
            return
        self._drain_status()
        if self.schedule_poll:
            self.schedule_poll(100, lambda: self._poll_status(generation))

    def start_log_capture(self) -> None:
        controller = self
        thread_id = threading.get_ident()

        class RunLogHandler(logging.Handler):
            def emit(self, record: logging.LogRecord) -> None:
                if record.thread == thread_id:
                    controller.append_status(self.format(record) + "\n")

        handler = RunLogHandler(level=logging.INFO)
        handler.setFormatter(logging.Formatter(
            "%(asctime)s [%(levelname)s] %(name)s - %(message)s",
            datefmt="%H:%M:%S",
        ))
        self._log_handler = handler
        logging.getLogger().addHandler(handler)

    def stop_log_capture(self) -> None:
        if self._log_handler is not None:
            logging.getLogger().removeHandler(self._log_handler)
            self._log_handler.close()
            self._log_handler = None

    def advance(self, detail: str | None = None) -> None:
        self.step_index = min(self.step_index + 1, len(self.steps) - 1)

        def _update() -> None:
            if self.steps:
                self.progress_bar.set((self.step_index + 1) / len(self.steps))
            self._render_steps()

        self.run_on_ui(_update)
        if detail:
            self.append_status(detail)

    def finish(self, success: bool, uncritical_error: bool = False) -> None:
        self.stop_log_capture()

        def _update() -> None:
            self._poll_generation += 1
            self._drain_status()
            if success and uncritical_error:
                self._set_state("warning", "Mit unkritischem Fehler beendet")
            elif success:
                self.step_index = len(self.steps) - 1
                self.progress_bar.set(1)
                self._render_steps()
                self._set_state("success", "Erfolgreich abgeschlossen")
            else:
                self._set_state("error", "Mit Fehlern beendet")

        self.run_on_ui(_update)

    def get_log_text(self) -> str:
        with self._status_lock:
            return "".join(self.log_buffer).strip()
