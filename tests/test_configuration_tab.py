import importlib
import pathlib
import sys
import types
import unittest
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))


class FakeWidget:
    def __init__(self, parent=None, **kwargs):
        self.parent = parent
        self.text = kwargs.get("text")
        self.kwargs = kwargs
        self.children = []
        self.pack_calls = 0
        if parent is not None and hasattr(parent, "children"):
            parent.children.append(self)

    def pack(self, **kwargs):
        self.pack_calls += 1

    def grid(self, **kwargs):
        pass

    def configure(self, **kwargs):
        self.kwargs.update(kwargs)
        if "text" in kwargs:
            self.text = kwargs["text"]

    def grid_columnconfigure(self, *args, **kwargs):
        pass

    def grid_rowconfigure(self, *args, **kwargs):
        pass


class FakeVariable:
    def __init__(self, value):
        self.value = value
        self.callbacks = {}
        self.next_trace_id = 0

    def get(self):
        return self.value

    def set(self, value):
        self.value = value
        for callback in self.callbacks.values():
            callback()

    def trace_add(self, _mode, callback):
        trace_id = str(self.next_trace_id)
        self.next_trace_id += 1
        self.callbacks[trace_id] = callback
        return trace_id

    def trace_remove(self, _mode, trace_id):
        del self.callbacks[trace_id]


def walk_widgets(widget):
    yield widget
    for child in widget.children:
        yield from walk_widgets(child)


fake_ctk = types.ModuleType("customtkinter")
for widget_name in ("CTkFrame", "CTkLabel", "CTkRadioButton", "CTkOptionMenu", "CTkCheckBox", "CTkButton"):
    setattr(fake_ctk, widget_name, FakeWidget)
fake_ctk.CTkFont = lambda **kwargs: None

fake_theme = types.ModuleType("ui.theme")
fake_theme.CARD_STYLE = {}
fake_theme.CARD_TITLE_COLOR = "title"
fake_theme.CONTINUE_BUTTON_STYLE = {}
fake_theme.PAGE_HEADING_COLOR = "heading"
fake_theme.PALE_BUTTON_STYLE = {}
fake_theme.create_scrollable_page = lambda parent: FakeWidget(parent)
fake_theme.create_section_card = lambda parent, **kwargs: (FakeWidget(parent), FakeWidget(parent))

with patch.dict(sys.modules, {"customtkinter": fake_ctk, "ui.theme": fake_theme}):
    configuration_tab = importlib.import_module("ui.configuration_tab")


class ConfigurationTabModeTests(unittest.TestCase):
    def _build_tab(self, advanced_mode):
        root = FakeWidget()
        variables = {
            "use_documents_var": FakeVariable(False),
            "target_drive_var": FakeVariable("Z:"),
            "include_file_storage_var": FakeVariable(False),
            "startmenu_mode_var": FakeVariable("win11"),
            "corporate_design_var": FakeVariable("INN-tegrativ"),
            "hidden_items_mode_var": FakeVariable("show"),
            "taskbar_alignment_var": FakeVariable("Center"),
            "show_taskbar_labels_var": FakeVariable(False),
            "reset_templates_var": FakeVariable(False),
            "enable_edge_profile_sync_var": FakeVariable(False),
            "enable_firm_mode_var": FakeVariable(False),
            "enable_com_sync_var": FakeVariable(False),
            "enable_office_preclose_var": FakeVariable(True),
            "enable_office_warmup_var": FakeVariable(False),
            "font_name_var": FakeVariable("Aptos"),
            "font_size_word_var": FakeVariable(11),
            "font_size_outlook_var": FakeVariable(12),
            "font_size_excel_var": FakeVariable(10),
        }
        refs = configuration_tab.build_configuration_tab(
            types.SimpleNamespace(tab=lambda _name: root),
            advanced_mode=advanced_mode,
            **variables,
            available_font_families=[],
            on_continue_to_execution=lambda: None,
            on_open_font_preview=lambda: None,
        )
        page = root.children[0]
        widgets = list(walk_widgets(page))
        cards = {}
        for child in widgets:
            if child.text in ("Datei-Vorlagen zurücksetzen", "Edge-Profile synchronisieren"):
                cards[child.text] = child.parent
        label_options = [child for child in widgets if child.text == "Beschriftungen für Symbole anzeigen"]
        storage_options = [
            child for child in widgets if child.text in ("Ja", "Nein, das mache ich selbst.")
        ]
        document_radio = next(
            child
            for child in widgets
            if child.kwargs.get("variable") is variables["use_documents_var"]
            and child.kwargs.get("value") is True
        )
        drive_radio = next(
            child
            for child in widgets
            if child.kwargs.get("variable") is variables["use_documents_var"]
            and child.kwargs.get("value") is False
        )
        return cards, label_options, variables, storage_options, refs, document_radio, drive_radio

    def test_reset_and_edge_sync_cards_are_hidden_in_simple_mode(self):
        cards, _checkbox, _variables, _storage_options, _refs, _document_radio, _drive_radio = self._build_tab(
            advanced_mode=False
        )

        self.assertEqual(
            {title: card.pack_calls for title, card in cards.items()},
            {"Datei-Vorlagen zurücksetzen": 0, "Edge-Profile synchronisieren": 0},
        )

    def test_reset_and_edge_sync_cards_are_visible_in_advanced_mode(self):
        cards, _checkbox, _variables, _storage_options, _refs, _document_radio, _drive_radio = self._build_tab(
            advanced_mode=True
        )

        self.assertEqual(
            {title: card.pack_calls for title, card in cards.items()},
            {"Datei-Vorlagen zurücksetzen": 1, "Edge-Profile synchronisieren": 1},
        )

    def test_taskbar_label_checkbox_uses_setting_variable_and_defaults_off(self):
        _cards, label_options, variables, _storage_options, _refs, _document_radio, _drive_radio = self._build_tab(
            advanced_mode=False
        )

        self.assertEqual(len(label_options), 1)
        self.assertEqual(label_options[0].text, "Beschriftungen für Symbole anzeigen")
        self.assertIs(label_options[0].kwargs["variable"], variables["show_taskbar_labels_var"])
        self.assertIs(label_options[0].kwargs["onvalue"], True)
        self.assertIs(label_options[0].kwargs["offvalue"], False)

    def test_file_storage_choices_use_the_setting_variable(self):
        _cards, _labels, variables, storage_options, _refs, _document_radio, _drive_radio = self._build_tab(
            advanced_mode=False
        )

        self.assertEqual([option.text for option in storage_options], ["Ja", "Nein, das mache ich selbst."])
        self.assertTrue(
            all(option.kwargs["variable"] is variables["include_file_storage_var"] for option in storage_options)
        )
        self.assertEqual([option.kwargs["value"] for option in storage_options], [True, False])

    def test_drive_selector_disables_when_documents_folder_is_selected(self):
        (
            _cards,
            _labels,
            variables,
            _storage_options,
            refs,
            document_radio,
            drive_radio,
        ) = self._build_tab(advanced_mode=False)
        drive_menu = refs["target_drive_menu"]

        self.assertEqual(drive_menu.kwargs["state"], "normal")
        variables["use_documents_var"].set(True)
        document_radio.kwargs["command"]()
        self.assertEqual(drive_menu.kwargs["state"], "disabled")

        variables["use_documents_var"].set(False)
        drive_radio.kwargs["command"]()
        self.assertEqual(drive_menu.kwargs["state"], "normal")

    def test_configuration_summary_refreshes_when_a_setting_changes(self):
        _cards, _labels, variables, _storage_options, refs, _document_radio, _drive_radio = self._build_tab(
            advanced_mode=False
        )
        summary = refs["configuration_summary_label"]
        self.assertIn("Laufwerk Z:\\", summary.text)

        variables["use_documents_var"].set(True)

        self.assertIn("Windows-Ordner „Dokumente“", summary.text)


if __name__ == "__main__":
    unittest.main()
