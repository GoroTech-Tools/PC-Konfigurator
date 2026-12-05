from __future__ import annotations

from typing import Any, Callable

import customtkinter as ctk

from ui.theme import CARD_STYLE, CARD_TITLE_COLOR, CONTINUE_BUTTON_STYLE, PAGE_HEADING_COLOR, PALE_BUTTON_STYLE, create_scrollable_page, create_section_card


def build_configuration_tab(
    tabview,
    *,
    advanced_mode,
    use_documents_var,
    target_drive_var,
    include_file_storage_var,
    startmenu_mode_var,
    corporate_design_var,
    hidden_items_mode_var,
    taskbar_alignment_var,
    show_taskbar_labels_var,
    reset_templates_var,
    enable_edge_profile_sync_var,
    enable_firm_mode_var,
    enable_com_sync_var,
    enable_office_preclose_var,
    enable_office_warmup_var,
    font_name_var,
    font_size_word_var,
    font_size_outlook_var,
    font_size_excel_var,
    available_font_families: list[str],
    on_continue_to_execution: Callable[[], None],
    on_open_font_preview: Callable[[], None],
) -> dict[str, Any]:
    """Erzeugt den Konfiguration-Tab und gibt benötigte Widget-Referenzen zurück."""
    config_frame = tabview.tab("Konfiguration")

    page = create_scrollable_page(config_frame)

    ctk.CTkLabel(
        page,
        text="Einstellungen",
        font=ctk.CTkFont(size=20, weight="bold"),
        text_color=PAGE_HEADING_COLOR,
        fg_color="transparent",
    ).pack(anchor="w", padx=8, pady=(2, 6))

    _storage_group, storage_body = create_section_card(
        page,
        title="Speicherort und Ablage",
        description="Legen Sie fest, wo Datei-Vorlagen gespeichert werden und ob zusätzlich eine Dateiablage eingerichtet wird.",
    )

    target_card = ctk.CTkFrame(storage_body, corner_radius=10, **CARD_STYLE)
    target_card.pack(fill="x", pady=(0, 6))
    ctk.CTkLabel(
        target_card,
        text="Zielverzeichnis für Datei-Vorlagen",
        font=ctk.CTkFont(size=15, weight="bold"),
        text_color=CARD_TITLE_COLOR,
    ).pack(anchor="w", padx=14, pady=(10, 3))
    ctk.CTkLabel(
        target_card,
        text="Wählen Sie, wo Office-Vorlagen gespeichert werden sollen.",
        justify="left",
        wraplength=440,
        text_color=("#4B5563", "#D1D5DB"),
    ).pack(anchor="w", padx=14, pady=(0, 6))
    target_body = ctk.CTkFrame(target_card, fg_color="transparent")
    target_body.pack(fill="x", padx=12, pady=(0, 8))

    drive_options = [f"{chr(i)}:" for i in range(ord("Z"), ord("C") - 1, -1)]
    drive_frame = ctk.CTkFrame(target_body)
    ctk.CTkLabel(drive_frame, text="Laufwerksbuchstabe:").pack(side="left", padx=5)

    drive_menu = ctk.CTkOptionMenu(drive_frame, variable=target_drive_var, values=drive_options, width=80)
    drive_menu.pack(side="left", padx=5)
    ctk.CTkLabel(
        drive_frame,
        text="Nur bei Laufwerkswahl aktiv.",
        font=ctk.CTkFont(size=10),
        text_color="gray",
    ).pack(side="left", padx=10)

    def update_drive_menu_state():
        drive_menu.configure(state="disabled" if use_documents_var.get() else "normal")

    ctk.CTkRadioButton(
        target_body,
        text="Laufwerk verwenden (z. B. Z: für BFW):",
        variable=use_documents_var,
        value=False,
        command=update_drive_menu_state,
    ).pack(anchor="w", padx=6, pady=2)
    drive_frame.pack(fill="x", padx=6, pady=(4, 8))

    ctk.CTkRadioButton(
        target_body,
        text="Windows-Ordner „Dokumente“ verwenden (OneDrive-Umleitungen werden berücksichtigt)",
        variable=use_documents_var,
        value=True,
        command=update_drive_menu_state,
    ).pack(anchor="w", padx=6, pady=(4, 6))
    update_drive_menu_state()

    storage_card = ctk.CTkFrame(storage_body, corner_radius=10, **CARD_STYLE)
    storage_card.pack(fill="x", pady=(0, 2))
    ctk.CTkLabel(
        storage_card,
        text="Ablagesystem",
        font=ctk.CTkFont(size=15, weight="bold"),
        text_color=CARD_TITLE_COLOR,
    ).pack(anchor="w", padx=14, pady=(10, 3))
    ctk.CTkLabel(
        storage_card,
        text="Wählen Sie aus, ob Ihnen neben den Datei-Vorlagen ein Ablagesystem für Ihre Dateien zur Verfügung gestellt werden soll.",
        justify="left",
        wraplength=960,
        text_color=("#4B5563", "#D1D5DB"),
    ).pack(anchor="w", padx=14, pady=(0, 6))
    ctk.CTkRadioButton(
        storage_card,
        text="Ja",
        variable=include_file_storage_var,
        value=True,
    ).pack(anchor="w", padx=20, pady=2)
    ctk.CTkRadioButton(
        storage_card,
        text="Nein, das mache ich selbst.",
        variable=include_file_storage_var,
        value=False,
    ).pack(anchor="w", padx=20, pady=(2, 10))

    _windows_group, windows_body = create_section_card(
        page,
        title="Windows-Oberfläche",
        description="Passen Sie Kontextmenü, Explorer-Anzeige und Taskleiste an.",
    )
    startmenu_card = ctk.CTkFrame(windows_body, corner_radius=10, **CARD_STYLE)
    startmenu_card.pack(fill="x", pady=(0, 6))
    ctk.CTkLabel(
        startmenu_card,
        text="Kontextmenü-Modus",
        font=ctk.CTkFont(size=15, weight="bold"),
        text_color=CARD_TITLE_COLOR,
    ).pack(anchor="w", padx=14, pady=(10, 3))
    ctk.CTkLabel(
        startmenu_card,
        text="Wählen Sie, welcher Kontextmenü-Modus beim Start des PC-Konfigurators gesetzt werden soll.",
        justify="left",
        wraplength=440,
        text_color=("#4B5563", "#D1D5DB"),
    ).pack(anchor="w", padx=14, pady=(0, 6))
    startmenu_body = ctk.CTkFrame(startmenu_card, fg_color="transparent")
    startmenu_body.pack(fill="x", padx=12, pady=(0, 8))

    ctk.CTkRadioButton(
        startmenu_body,
        text="Windows 11-Kontextmenü bevorzugen (empfohlen)",
        variable=startmenu_mode_var,
        value="win11",
    ).pack(anchor="w", padx=6, pady=2)

    ctk.CTkRadioButton(
        startmenu_body,
        text="Klassisches Kontextmenü dauerhaft aktivieren (Fallback)",
        variable=startmenu_mode_var,
        value="classic",
    ).pack(anchor="w", padx=6, pady=(2, 6))

    _office_group, office_body = create_section_card(
        page,
        title="Office und Vorlagen",
        description="Wählen Sie Corporate Design und Schriftvorgaben für Ihre Office-Anwendungen.",
    )
    design_card = ctk.CTkFrame(office_body, corner_radius=10, **CARD_STYLE)
    design_card.pack(fill="x", pady=(0, 6))
    ctk.CTkLabel(
        design_card,
        text="Corporate Design",
        font=ctk.CTkFont(size=15, weight="bold"),
        text_color=CARD_TITLE_COLOR,
    ).pack(anchor="w", padx=14, pady=(10, 3))
    ctk.CTkLabel(
        design_card,
        text="Das gewählte Design wird in Word, Excel und Outlook übernommen.",
        justify="left",
        wraplength=440,
        text_color=("#4B5563", "#D1D5DB"),
    ).pack(anchor="w", padx=14, pady=(0, 6))
    design_body = ctk.CTkFrame(design_card, fg_color="transparent")
    design_body.pack(fill="x", padx=12, pady=(0, 8))
    for label, value in (("INN-tegrativ", "INN-tegrativ"), ("Duisdorfer BüroKonzept (DBK)", "DBK"), ("Careli", "Careli")):
        ctk.CTkRadioButton(
            design_body,
            text=label,
            variable=corporate_design_var,
            value=value,
        ).pack(anchor="w", padx=6, pady=2)

    hidden_items_card = ctk.CTkFrame(windows_body, corner_radius=10, **CARD_STYLE)
    hidden_items_card.pack(fill="x", pady=(0, 6))
    ctk.CTkLabel(
        hidden_items_card,
        text="Ausgeblendete Elemente",
        font=ctk.CTkFont(size=15, weight="bold"),
        text_color=CARD_TITLE_COLOR,
    ).pack(anchor="w", padx=14, pady=(10, 3))
    ctk.CTkLabel(
        hidden_items_card,
        text="Wählen Sie, ob ausgeblendete Elemente im Explorer standardmäßig angezeigt werden.",
        justify="left",
        wraplength=440,
        text_color=("#4B5563", "#D1D5DB"),
    ).pack(anchor="w", padx=14, pady=(0, 6))
    hidden_items_body = ctk.CTkFrame(hidden_items_card, fg_color="transparent")
    hidden_items_body.pack(fill="x", padx=12, pady=(0, 8))

    ctk.CTkRadioButton(
        hidden_items_body,
        text="standardmäßig ausblenden",
        variable=hidden_items_mode_var,
        value="hide",
    ).pack(anchor="w", padx=6, pady=2)

    ctk.CTkRadioButton(
        hidden_items_body,
        text="standardmäßig anzeigen (empfohlen)",
        variable=hidden_items_mode_var,
        value="show",
    ).pack(anchor="w", padx=6, pady=(2, 6))

    if advanced_mode:
        _advanced_group, advanced_body = create_section_card(
            page,
            title="Erweiterte Optionen",
            description="Optionale Funktionen für Wartung und verwaltete Firmenumgebungen.",
        )
    else:
        advanced_body = ctk.CTkFrame(page, fg_color="transparent")
    reset_templates_card = ctk.CTkFrame(advanced_body, corner_radius=10, **CARD_STYLE)
    if advanced_mode:
        reset_templates_card.pack(fill="x", padx=4, pady=(0, 6))
    ctk.CTkLabel(
        reset_templates_card,
        text="Datei-Vorlagen zurücksetzen",
        font=ctk.CTkFont(size=15, weight="bold"),
        text_color=CARD_TITLE_COLOR,
    ).pack(anchor="w", padx=14, pady=(10, 3))
    ctk.CTkLabel(
        reset_templates_card,
        text=(
            "Beim nächsten Lauf werden alle vorhandenen Datei-Vorlagen gelöscht und durch den aktuellen "
            "Programmstand ersetzt. Eigene oder geänderte Vorlagen gehen dabei unwiderruflich verloren. "
            "Standardmäßig deaktiviert; beim Aktivieren erscheint eine zusätzliche Bestätigung."
        ),
        justify="left",
        wraplength=960,
        text_color=("#4B5563", "#D1D5DB"),
    ).pack(anchor="w", padx=14, pady=(0, 6))
    ctk.CTkCheckBox(
        reset_templates_card,
        text="Beim nächsten Lauf alle vorhandenen Datei-Vorlagen ersetzen",
        variable=reset_templates_var,
        onvalue=True,
        offvalue=False,
    ).pack(anchor="w", padx=14, pady=(0, 10))

    edge_sync_card = ctk.CTkFrame(advanced_body, corner_radius=10, **CARD_STYLE)
    if advanced_mode:
        edge_sync_card.pack(fill="x", padx=4, pady=(0, 6))
    ctk.CTkLabel(
        edge_sync_card,
        text="Edge-Profile synchronisieren",
        font=ctk.CTkFont(size=15, weight="bold"),
        text_color=CARD_TITLE_COLOR,
    ).pack(anchor="w", padx=14, pady=(10, 3))
    ctk.CTkLabel(
        edge_sync_card,
        text=(
            "Sichert/aktualisiert Microsoft-Edge-Profile und Outlook-Signaturen im Zielverzeichnis "
            "(ZIP-komprimiert). Das Zippen größerer Edge-Profile kann spürbar Zeit kosten. "
            "Standardmäßig deaktiviert."
        ),
        justify="left",
        wraplength=960,
        text_color=("#4B5563", "#D1D5DB"),
    ).pack(anchor="w", padx=14, pady=(0, 6))
    ctk.CTkCheckBox(
        edge_sync_card,
        text="Edge-Profile und E-Mail-Signaturen bei jedem Lauf sichern/wiederherstellen",
        variable=enable_edge_profile_sync_var,
        onvalue=True,
        offvalue=False,
    ).pack(anchor="w", padx=14, pady=(0, 10))

    taskbar_card = ctk.CTkFrame(windows_body, corner_radius=10, **CARD_STYLE)
    taskbar_card.pack(fill="x", pady=(0, 2))
    ctk.CTkLabel(
        taskbar_card,
        text="Taskleisten-Ausrichtung",
        font=ctk.CTkFont(size=15, weight="bold"),
        text_color=CARD_TITLE_COLOR,
    ).pack(anchor="w", padx=14, pady=(10, 3))
    ctk.CTkRadioButton(
        taskbar_card,
        text="Zentriert (Windows-Standard)",
        variable=taskbar_alignment_var,
        value="Center",
    ).pack(anchor="w", padx=20, pady=2)
    ctk.CTkRadioButton(
        taskbar_card,
        text="Linksbündig",
        variable=taskbar_alignment_var,
        value="Left",
    ).pack(anchor="w", padx=20, pady=(2, 10))
    ctk.CTkCheckBox(
        taskbar_card,
        text="Beschriftungen für Symbole anzeigen",
        variable=show_taskbar_labels_var,
        onvalue=True,
        offvalue=False,
    ).pack(anchor="w", padx=20, pady=(2, 10))

    _font_card, font_body = create_section_card(
        office_body,
        title="Schriftart-Konfiguration",
        description="Die gewählte Schrift wird in Templates und Office-Einstellungen übernommen.",
    )

    ctk.CTkLabel(
        font_body,
        text=(
            "Hinweis: Classic Outlook übernimmt diese Vorgaben zuverlässig. "
            "Die moderne Outlook-Ansicht kann lokale Standard-Schriftarten/-größen "
            "teilweise ignorieren."
        ),
        font=ctk.CTkFont(size=11),
        text_color="gray",
        wraplength=960,
    ).pack(anchor="w", padx=6, pady=(0, 3))

    selection_row = ctk.CTkFrame(font_body, fg_color="transparent")
    selection_row.pack(fill="x", padx=6, pady=(3, 6))
    selection_row.grid_columnconfigure(0, weight=1)
    selection_row.grid_columnconfigure(1, weight=1)
    selection_row.grid_rowconfigure(0, weight=1)

    font_frame = ctk.CTkFrame(selection_row, **CARD_STYLE)
    font_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 6), pady=3)

    ctk.CTkLabel(
        font_frame,
        text="Schriftart",
        font=ctk.CTkFont(size=13, weight="bold"),
        text_color=CARD_TITLE_COLOR,
    ).pack(anchor="w", padx=10, pady=(8, 2))

    ctk.CTkOptionMenu(
        font_frame,
        variable=font_name_var,
        values=available_font_families,
    ).pack(anchor="w", padx=10, pady=(4, 8))

    ctk.CTkButton(
        font_frame,
        text="Font-Vorschau in Fenster öffnen",
        command=on_open_font_preview,
        width=260,
        height=34,
        **PALE_BUTTON_STYLE,
    ).pack(anchor="w", padx=10, pady=(0, 8))

    size_frame = ctk.CTkFrame(selection_row, **CARD_STYLE)
    size_frame.grid(row=0, column=1, sticky="nsew", padx=(6, 0), pady=3)

    ctk.CTkLabel(
        size_frame,
        text="Schriftgrößen",
        font=ctk.CTkFont(size=13, weight="bold"),
        text_color=CARD_TITLE_COLOR,
    ).pack(anchor="w", padx=10, pady=(8, 2))

    size_inner = ctk.CTkFrame(size_frame, fg_color="transparent")
    size_inner.pack(fill="x", padx=10, pady=(4, 8))

    ctk.CTkLabel(size_inner, text="Word:").pack(anchor="w", padx=2)
    ctk.CTkOptionMenu(size_inner, variable=font_size_word_var, values=["10", "11", "12"]).pack(anchor="w", padx=2, pady=(2, 6))

    ctk.CTkLabel(size_inner, text="Outlook:").pack(anchor="w", padx=2)
    ctk.CTkOptionMenu(size_inner, variable=font_size_outlook_var, values=["10", "11", "12", "13", "14"]).pack(anchor="w", padx=2, pady=(2, 6))

    ctk.CTkLabel(size_inner, text="Excel:").pack(anchor="w", padx=2)
    ctk.CTkOptionMenu(size_inner, variable=font_size_excel_var, values=["10", "11", "12"]).pack(anchor="w", padx=2, pady=(2, 2))

    if not advanced_mode:
        recommended_card = ctk.CTkFrame(page, corner_radius=10, **CARD_STYLE)
        recommended_card.pack(fill="x", padx=4, pady=(6, 6))
        ctk.CTkLabel(
            recommended_card,
            text="Empfohlene Routine",
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=CARD_TITLE_COLOR,
        ).pack(anchor="w", padx=14, pady=(10, 3))
        ctk.CTkLabel(
            recommended_card,
            text=(
                "Die EXE verwendet die empfohlene Standardkonfiguration. "
                "Optionale COM-/Warm-up-Einstellungen und der robuste Firmenmodus "
                "sind im erweiterten Modus verfügbar."
            ),
            justify="left",
            wraplength=960,
            text_color=("#4B5563", "#D1D5DB"),
        ).pack(anchor="w", padx=14, pady=(0, 10))

    com_card = ctk.CTkFrame(advanced_body, corner_radius=10, **CARD_STYLE)
    if advanced_mode:
        com_card.pack(fill="x", padx=4, pady=(6, 6))

    ctk.CTkLabel(
        com_card,
        text="COM-Synchronisierung (optional)",
        font=ctk.CTkFont(size=15, weight="bold"),
        text_color=CARD_TITLE_COLOR,
    ).pack(anchor="w", padx=14, pady=(10, 3))

    ctk.CTkLabel(
        com_card,
        text=(
            "Standardmäßig arbeitet der PC-Konfigurator schnell/stabil über Registry/XML. "
            "Aktivieren Sie COM nur bei Bedarf (z. B. wenn Office auf einzelnen Firmenrechnern "
            "nicht alle Font-Defaults übernimmt)."
        ),
        justify="left",
        wraplength=960,
        text_color=("#4B5563", "#D1D5DB"),
    ).pack(anchor="w", padx=14, pady=(0, 6))

    ctk.CTkCheckBox(
        com_card,
        text="COM-Synchronisierung für Word/Excel aktivieren (langsamer, aber robuster)",
        variable=enable_com_sync_var,
        onvalue=True,
        offvalue=False,
    ).pack(anchor="w", padx=14, pady=(0, 10))

    preclose_card = ctk.CTkFrame(advanced_body, corner_radius=10, **CARD_STYLE)
    if advanced_mode:
        preclose_card.pack(fill="x", padx=4, pady=(0, 6))

    ctk.CTkLabel(
        preclose_card,
        text="Office vor Konfiguration schließen (empfohlen)",
        font=ctk.CTkFont(size=15, weight="bold"),
        text_color=CARD_TITLE_COLOR,
    ).pack(anchor="w", padx=14, pady=(10, 3))

    ctk.CTkLabel(
        preclose_card,
        text=(
            "Beendet Word, Excel und Outlook vor dem Konfigurationslauf. "
            "Das reduziert Datei-Locks und erhöht die Erfolgsquote in Firmenumgebungen."
        ),
        justify="left",
        wraplength=960,
        text_color=("#4B5563", "#D1D5DB"),
    ).pack(anchor="w", padx=14, pady=(0, 6))

    ctk.CTkCheckBox(
        preclose_card,
        text="Office-Anwendungen vor dem Lauf automatisch schließen",
        variable=enable_office_preclose_var,
        onvalue=True,
        offvalue=False,
    ).pack(anchor="w", padx=14, pady=(0, 10))

    warmup_card = ctk.CTkFrame(advanced_body, corner_radius=10, **CARD_STYLE)
    if advanced_mode:
        warmup_card.pack(fill="x", padx=4, pady=(0, 6))

    ctk.CTkLabel(
        warmup_card,
        text="Office-Warm-up (optional)",
        font=ctk.CTkFont(size=15, weight="bold"),
        text_color=CARD_TITLE_COLOR,
    ).pack(anchor="w", padx=14, pady=(10, 3))

    ctk.CTkLabel(
        warmup_card,
        text=(
            "Initialisiert Word und Excel kurz vor dem Lauf. "
            "Hilft bei LTSC-/Profilumgebungen, in denen Defaults sonst erst verzögert greifen."
        ),
        justify="left",
        wraplength=960,
        text_color=("#4B5563", "#D1D5DB"),
    ).pack(anchor="w", padx=14, pady=(0, 6))

    ctk.CTkCheckBox(
        warmup_card,
        text="Word/Excel vor der Konfiguration kurz initialisieren",
        variable=enable_office_warmup_var,
        onvalue=True,
        offvalue=False,
    ).pack(anchor="w", padx=14, pady=(0, 10))

    firm_card = ctk.CTkFrame(advanced_body, corner_radius=10, **CARD_STYLE)
    if advanced_mode:
        firm_card.pack(fill="x", padx=4, pady=(0, 6))

    ctk.CTkLabel(
        firm_card,
        text="Firmenmodus (robust)",
        font=ctk.CTkFont(size=15, weight="bold"),
        text_color=CARD_TITLE_COLOR,
    ).pack(anchor="w", padx=14, pady=(10, 3))

    ctk.CTkLabel(
        firm_card,
        text=(
            "Schaltet COM-Synchronisierung, das automatische Schließen von Office vor dem Lauf "
            "und das Word/Excel-Warm-up ein. Diese Einzeloptionen können Sie weiterhin separat anpassen."
        ),
        justify="left",
        wraplength=960,
        text_color=("#4B5563", "#D1D5DB"),
    ).pack(anchor="w", padx=14, pady=(0, 6))

    ctk.CTkCheckBox(
        firm_card,
        text="Firmenmodus-Voreinstellung anwenden (empfohlen bei Office LTSC/Firmenrichtlinien)",
        variable=enable_firm_mode_var,
        onvalue=True,
        offvalue=False,
    ).pack(anchor="w", padx=14, pady=(0, 10))

    _summary_card, summary_body = create_section_card(
        page,
        title="Ihre Auswahl vor der Ausführung",
        description="Prüfen Sie die Einstellungen, bevor Sie zum Start wechseln.",
    )
    summary_label = ctk.CTkLabel(
        summary_body,
        justify="left",
        anchor="w",
        wraplength=960,
        text_color=("#4B5563", "#D1D5DB"),
    )
    summary_label.pack(anchor="w", padx=6, pady=(0, 4))

    def update_summary(*_args):
        destination = (
            "Windows-Ordner „Dokumente“ (OneDrive-Umleitungen berücksichtigt)"
            if use_documents_var.get()
            else f"Laufwerk {target_drive_var.get()}\\"
        )
        lines = [
            f"• Speicherort für Datei-Vorlagen: {destination}",
            f"• Dateiablage: {'Ja' if include_file_storage_var.get() else 'Nein'}",
            f"• Kontextmenü: {'Windows 11' if startmenu_mode_var.get() == 'win11' else 'klassisch'}",
            f"• Corporate Design: {corporate_design_var.get()}",
            f"• Explorer: ausgeblendete Elemente {'anzeigen' if hidden_items_mode_var.get() == 'show' else 'ausblenden'}",
            (
                f"• Taskleiste: {'zentriert' if taskbar_alignment_var.get() == 'Center' else 'linksbündig'}, "
                f"Symbolbeschriftungen {'an' if show_taskbar_labels_var.get() else 'aus'}"
            ),
            (
                f"• Office-Schrift: {font_name_var.get()} "
                f"(Word {font_size_word_var.get()} pt, Outlook {font_size_outlook_var.get()} pt, "
                f"Excel {font_size_excel_var.get()} pt)"
            ),
        ]
        if advanced_mode:
            lines.extend(
                [
                    f"• Datei-Vorlagen beim nächsten Lauf ersetzen: {'Ja' if reset_templates_var.get() else 'Nein'}",
                    f"• Edge-Profile und Signaturen sichern: {'Ja' if enable_edge_profile_sync_var.get() else 'Nein'}",
                    (
                        "• Erweiterte Office-Optionen: "
                        f"Firmenmodus {'an' if enable_firm_mode_var.get() else 'aus'}, "
                        f"COM-Synchronisierung {'an' if enable_com_sync_var.get() else 'aus'}, "
                        f"Office vor Lauf schließen {'an' if enable_office_preclose_var.get() else 'aus'}, "
                        f"Warm-up {'an' if enable_office_warmup_var.get() else 'aus'}"
                    ),
                ]
            )
        summary_label.configure(text="\n".join(lines))

    summary_vars = [
        use_documents_var,
        target_drive_var,
        include_file_storage_var,
        startmenu_mode_var,
        corporate_design_var,
        hidden_items_mode_var,
        taskbar_alignment_var,
        show_taskbar_labels_var,
        font_name_var,
        font_size_word_var,
        font_size_outlook_var,
        font_size_excel_var,
    ]
    if advanced_mode:
        summary_vars.extend(
            [
                reset_templates_var,
                enable_edge_profile_sync_var,
                enable_firm_mode_var,
                enable_com_sync_var,
                enable_office_preclose_var,
                enable_office_warmup_var,
            ]
        )
    summary_traces = [
        (variable, variable.trace_add("write", update_summary))
        for variable in summary_vars
    ]
    update_summary()

    _next_card, next_body = create_section_card(
        page,
        title="Nächster Schritt",
        description=None,
    )

    next_row = ctk.CTkFrame(next_body, fg_color="transparent")
    next_row.pack(fill="x", padx=6, pady=(2, 2))
    next_row.grid_columnconfigure(0, weight=1)
    next_row.grid_columnconfigure(1, weight=1)

    ctk.CTkLabel(
        next_row,
        text="Wenn die Einstellungen passen, wechseln Sie zur Ausführung.",
        justify="left",
        wraplength=420,
        text_color=("#4B5563", "#D1D5DB"),
    ).grid(row=0, column=0, sticky="w", padx=(0, 10), pady=2)

    ctk.CTkButton(
        next_row,
        text="Weiter",
        command=on_continue_to_execution,
        font=ctk.CTkFont(weight="bold"),
        width=220,
        height=38,
        **CONTINUE_BUTTON_STYLE,
    ).grid(row=0, column=1, sticky="e", padx=(10, 0), pady=2)

    return {
        "target_drive_menu": drive_menu,
        "configuration_summary_label": summary_label,
        "configuration_summary_traces": summary_traces,
    }
