import pathlib
import logging
import sys
import threading
import types
import unittest
from unittest.mock import MagicMock, patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))

from ui.execution_flow import (
    _building_blocks_update_failed,
    run_full_configuration_flow,
    run_office_configuration_flow,
)

theme_module = types.ModuleType("ui.theme")
theme_module.get_status_color = lambda kind: kind
with patch.dict(sys.modules, {"ui.theme": theme_module}):
    from ui.run_controller import ExecutionRunController


class BuildingBlocksUpdateFailureTests(unittest.TestCase):
    def test_reports_missing_or_failed_building_blocks_as_uncritical(self):
        self.assertTrue(_building_blocks_update_failed({"building_blocks": {}}))
        self.assertTrue(_building_blocks_update_failed({"building_blocks": {"Building Blocks.dotx": False}}))

    def test_does_not_report_success_or_other_template_failures_as_building_blocks_errors(self):
        self.assertFalse(_building_blocks_update_failed({"building_blocks": {"Building Blocks.dotx": True}}))
        self.assertFalse(_building_blocks_update_failed({"normal_dotm": False}))
        self.assertFalse(_building_blocks_update_failed({}))


class OfficeDataSourceShortcutFlowTests(unittest.TestCase):
    def run_flow(self, sync_result):
        status = []
        finish = MagicMock()
        office = MagicMock()
        office.configure_all_settings.return_value = {"success": True}
        run_office_configuration_flow(
            root_update=lambda: None,
            install_all_fonts=lambda: {"success": True},
            get_office_settings_from_gui=lambda: {},
            office_configurator=office,
            edge_profile_manager=MagicMock(),
            reset_file_templates=lambda settings: {"performed": False},
            sync_file_templates=lambda settings: sync_result,
            advance_step=lambda message: None,
            append_status=status.append,
            add_registry_restart_notice=lambda: None,
            finish_progress=finish,
        )
        return "".join(status), finish

    def test_link_failure_is_reported_and_fails_completion(self):
        status, finish = self.run_flow({
            "success": True, "data_source_shortcut": {"success": False, "error": "Zugriff verweigert"},
        })
        self.assertIn("Datenquellen-Verknüpfung fehlgeschlagen: Zugriff verweigert", status)
        finish.assert_called_once_with(success=False, uncritical_error=False)

    def test_sync_failure_fails_completion(self):
        status, finish = self.run_flow({"success": False, "error": "Synchronisation fehlgeschlagen"})
        self.assertIn("Synchronisation fehlgeschlagen", status)
        finish.assert_called_once_with(success=False, uncritical_error=False)

    def test_link_success_is_reported(self):
        status, finish = self.run_flow({"success": True, "data_source_shortcut": {"success": True}})
        self.assertIn("Verknüpfung für Kontaktdaten", status)
        finish.assert_called_once_with(success=True, uncritical_error=False)

    def test_full_configuration_reports_link_failure(self):
        status = []
        finish = MagicMock()
        office = MagicMock()
        office.configure_all_settings.return_value = {"success": True}
        templates = MagicMock()
        templates.update_font_in_templates.return_value = {"normal_dotm": True}
        templates.copy_templates_to_user.return_value = {"normal_dotm": True}
        templates.verify_user_template_fonts.return_value = {"success": True}
        system = MagicMock()
        system.get_system_info.return_value = {"platform": "Windows"}
        run_full_configuration_flow(
            root_update=lambda: None,
            system_checker=system,
            install_all_fonts=lambda: {"success": True},
            get_office_settings_from_gui=lambda: {},
            office_configurator=office,
            edge_profile_manager=MagicMock(),
            template_manager=templates,
            safe_office_config=MagicMock(),
            reset_file_templates=lambda settings: {"performed": False},
            sync_file_templates=lambda settings: {
                "success": True, "data_source_shortcut": {"success": False, "error": "Fehler"},
            },
            get_office_font_name=lambda: "Arial",
            get_font_size_word=lambda: 11,
            get_font_size_outlook=lambda: 11,
            get_font_size_excel=lambda: 11,
            advance_step=lambda message: None,
            append_status=status.append,
            add_registry_restart_notice=lambda: None,
            finish_progress=finish,
        )
        self.assertIn("Datenquellen-Verknüpfung fehlgeschlagen: Fehler", "".join(status))
        finish.assert_called_once_with(success=False, uncritical_error=False)


class FinishExecutionProgressTests(unittest.TestCase):
    def _make_controller(self):
        state_label = types.SimpleNamespace(values={})
        state_label.configure = lambda **values: state_label.values.update(values)
        progress_bar = types.SimpleNamespace(set=lambda value: None)
        steps_label = types.SimpleNamespace(configure=lambda **values: None)
        status_textbox = types.SimpleNamespace()
        controller = ExecutionRunController(
            lambda callback: callback(),
            state_label,
            progress_bar,
            steps_label,
            status_textbox,
        )
        return controller, state_label

    def test_shows_uncritical_error_completion(self):
        controller, state_label = self._make_controller()

        controller.finish(success=True, uncritical_error=True)

        self.assertEqual(state_label.values["text"], "Mit unkritischem Fehler beendet")
        self.assertEqual(state_label.values["text_color"], "warning")

    def test_regular_failure_takes_precedence_over_uncritical_error(self):
        controller, state_label = self._make_controller()

        controller.finish(success=False, uncritical_error=True)

        self.assertEqual(state_label.values["text"], "Mit Fehlern beendet")
        self.assertEqual(state_label.values["text_color"], "error")

    def test_other_failures_keep_error_completion(self):
        controller, state_label = self._make_controller()

        controller.finish(success=False)

        self.assertEqual(state_label.values["text"], "Mit Fehlern beendet")
        self.assertEqual(state_label.values["text_color"], "error")


class ExecutionLogTests(unittest.TestCase):
    def setUp(self):
        self.callbacks = []
        self.textbox = MagicMock()
        self.controller = ExecutionRunController(
            lambda callback: callback(),
            MagicMock(),
            MagicMock(),
            MagicMock(),
            self.textbox,
            schedule_poll=lambda delay, callback: self.callbacks.append(callback),
        )
        self.controller.reset("full", "Start\n")
        self.logger = logging.getLogger("test.execution_log")
        self.old_level = self.logger.level
        self.logger.setLevel(logging.INFO)
        self.addCleanup(self.logger.setLevel, self.old_level)
        self.addCleanup(self.controller.stop_log_capture)

    def test_worker_logs_are_displayed_and_saved_in_order(self):
        self.controller.start_log_capture()
        self.controller.append_status("Schritt\n")
        self.logger.info("Datei kopiert")
        self.logger.warning("Hinweis")
        self.controller.append_status("Fertig\n")
        self.callbacks.pop(0)()

        text = self.controller.get_log_text()
        self.assertRegex(text, r"Schritt\n\d\d:\d\d:\d\d \[INFO\] test.execution_log - Datei kopiert\n")
        self.assertIn("[WARNING] test.execution_log - Hinweis\nFertig", text)
        displayed = "".join(call.args[1] for call in self.textbox.insert.call_args_list)
        self.assertIn("Datei kopiert", displayed)
        self.controller.finish(success=True)
        self.logger.info("Nach dem Lauf")
        self.assertNotIn("Nach dem Lauf", self.controller.get_log_text())

    def test_other_threads_are_not_captured_and_finish_flushes_pending_output(self):
        self.controller.start_log_capture()
        other = threading.Thread(target=lambda: self.logger.warning("Anderer Thread"))
        other.start()
        other.join()
        self.logger.error("Lauffehler")
        self.controller.finish(success=False)
        self.assertIn("Lauffehler", self.controller.get_log_text())
        self.assertNotIn("Anderer Thread", self.controller.get_log_text())
        displayed = "".join(call.args[1] for call in self.textbox.insert.call_args_list)
        self.assertIn("Lauffehler", displayed)
        self.callbacks.pop(0)()
        self.assertFalse(self.callbacks)

    def test_rebuilding_tab_preserves_log_and_pending_messages(self):
        self.controller.start_log_capture()
        self.logger.info("Vor Umbau")
        replacement = MagicMock()
        self.controller.rebind_widgets(MagicMock(), MagicMock(), MagicMock(), replacement)
        self.logger.info("Nach Umbau")
        self.callbacks.pop(0)()
        displayed = "".join(call.args[1] for call in replacement.insert.call_args_list)
        self.assertEqual(displayed.count("Vor Umbau"), 1)
        self.assertEqual(displayed.count("Nach Umbau"), 1)


if __name__ == "__main__":
    unittest.main()
