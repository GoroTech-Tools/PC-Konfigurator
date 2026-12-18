import pathlib
import sys
import tkinter
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))

try:
    import customtkinter as ctk

    from ui.theme import create_scrollable_page, create_section_card
except ModuleNotFoundError as exc:
    if exc.name != "customtkinter":
        raise
    ctk = None


@unittest.skipIf(ctk is None, "customtkinter is not installed")
class ScrollablePageThemeTests(unittest.TestCase):
    def setUp(self):
        ctk.set_appearance_mode("light")
        try:
            self.root = ctk.CTk()
        except tkinter.TclError:
            self.skipTest("No graphical display available")

    def tearDown(self):
        self.root.destroy()
        ctk.set_appearance_mode("light")

    def test_page_colors_follow_tab_background_after_mode_changes(self):
        tabview = ctk.CTkTabview(self.root)
        tabview.pack()
        tabview.add("Start")
        tabview.add("Logs")

        start = ctk.CTkFrame(tabview.tab("Start"), fg_color="transparent")
        start.pack()
        start_heading = ctk.CTkLabel(start, text="Start", fg_color="transparent")
        start_heading.pack()
        start_card, _ = create_section_card(start, title="Start")

        page = create_scrollable_page(tabview.tab("Logs"))
        heading = ctk.CTkLabel(page, text="Logs", fg_color="transparent")
        heading.pack()
        card, _ = create_section_card(page, title="Logs")

        for mode in ("light", "dark", "system", "light"):
            with self.subTest(mode=mode):
                ctk.set_appearance_mode(mode)
                self.root.update()
                tab_color = self.root.winfo_rgb(tabview.tab("Logs").cget("fg_color"))
                self.assertEqual(self.root.winfo_rgb(page._parent_canvas.cget("bg")), tab_color)
                for widget in (start_heading, start_card, heading, card):
                    color = widget._apply_appearance_mode(widget.cget("bg_color"))
                    self.assertEqual(self.root.winfo_rgb(color), tab_color)

        tabview = ctk.CTkTabview(self.root, fg_color="transparent")
        tabview.pack()
        tabview.add("Logs")
        page = create_scrollable_page(tabview.tab("Logs"))
        heading = ctk.CTkLabel(page, text="Logs", fg_color="transparent")
        heading.pack()

        ctk.set_appearance_mode("dark")
        self.root.update()
        tab_color = self.root.winfo_rgb(tabview.tab("Logs").cget("fg_color"))
        color = heading._apply_appearance_mode(heading.cget("bg_color"))
        self.assertEqual(self.root.winfo_rgb(color), tab_color)
        self.assertEqual(self.root.winfo_rgb(page._parent_canvas.cget("bg")), tab_color)


if __name__ == "__main__":
    unittest.main()
