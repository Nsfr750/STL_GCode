"""
Translation strings for STL to G-Code v{version}.
"""

# List of available language codes
LANGUAGES = ["en", "it"]

# Translation strings organized by language
TRANSLATIONS = {
    "en": {
        # Application
        "app_title": "STL to G-Code v{version}",
        
        # Menu items
        "file_menu": {
            "title": "&File",
            "open_stl": "&Open STL...",
            "open_gcode": "Open &G-code...",
            "save_gcode": "&Save G-code...",
            "recent_files": "Recent Files",
            "exit": "E&xit"
        },
        "edit_menu": {
            "title": "&Edit",
            "settings": "&Settings..."
        },
        "view_menu": {
            "title": "&View",
            "show_log": "Show &Log",
            "language": "&Language"
        },
        "help_menu": {
            "title": "&Help",
            "documentation": "&Documentation...",
            "help": "&Help",
            "check_updates": "Check for &Updates...",
            "about": "&About...",
            "sponsor": "&Sponsor..."
        },
        
        # About text
        "about_title": "About",
        "app_name": "STL to G-Code",
        "version": "Version {version}",
        "github": "GitHub",
        "system_information": "System Information",
        "operating_system": "Operating System",
        "error_loading_system_info": "Error loading system information",
        "about_description": "This application is developed and maintained by a single developer.\nYour support helps keep the project alive and allows for new features and improvements.",
        "copyright": "(c) 2025 Nsfr750",
        "license": "Licensed under the GPLv3 License",

        # Sponsor dialog
        "support_title": "Support STL to G-Code",
        "support_project": "Support the Project",
        "support_project_header": "Support STL to G-Code",
        "support_project_description": "This application is developed and maintained by a single developer.\nYour support helps keep the project alive and allows for new features and improvements.",
        "support_on_patreon": "Support on Patreon",
        "donate_via_paypal": "Donate with PayPal",
        "copy_address": "Copy Address",
        "address_copied": "Address Copied",
        "address_copied_to_clipboard": "address copied to clipboard",
        "support_development": "Support Development",
        "support_app_name": "Support STL to G-Code",
        "support_message": "If you find this application useful, we invite you to support its development.\n\nYour support helps cover hosting costs and encourages further development.",
        "github_sponsors": "GitHub Sponsors",
        "paypal_donation": "PayPal Donation",
        "monero": "Monero",
        "scan_to_donate_xmr": "Scan to donate XMR",
        "qr_generation_failed": "QR code generation failed",
        "ways_to_support": "Ways to Support",
        "other_ways_to_help": "Other Ways to Help",
        "star_on_github": "Star the project on",
        "report_bugs": "Report bugs and suggest features",
        "share_with_others": "Share with others who might find it useful",
        "copied": "Copied!",
        "close": "Close",
        "donate_with_paypal": "Donate with PayPal",
        "copy_monero_address": "Copy Monero Address",

        # Log viewer
        "log_viewer": "Log Viewer",
        "filter_logs": "Filter Logs",
        "no_log_file": "No log file available.",
        "error_reading_log": "Error reading log file: {error}",
        "clear_logs": "Clear Logs",
        "confirm_clear_logs": "Are you sure you want to clear all logs? This action cannot be undone.",
        "save_logs": "Save Logs",
        "save_log_file": "Save Log File",
        "log_files": "Log Files (*.log);;All Files (*)",
        "logs_saved": "Logs successfully saved to: {path}",
        "failed_save_logs": "Failed to save log file: {error}",
        "log_level": "Log Level",
        "all_levels": "All Levels",
        "refresh": "Refresh",
        "select_log_file": "Select Log File",
        "no_logs_found": "No Logs Found",
        "log_level_filters": "Log Level Filters",
        "clear_log": "Clear Log",
        "save_as": "Save As",
        "no_logs_available": "No Logs Available",
        
        # Log Viewer Translations
        "log_viewer.title": "Log Viewer",
        "log_viewer_log_file_label": "Log File:",
        "log_viewer.labels.log_level": "Log Level:",
        "log_viewer.clear_button": "Clear Logs",
        "log_viewer.levels.info": "Log Level Info",
        
        # Log Level Options
        "log_viewer.levels.all": "ALL",
        "log_viewer.levels.debug": "DEBUG",
        "log_viewer.levels.info": "INFO",
        "log_viewer.levels.warning": "WARNING",
        "log_viewer.levels.error": "ERROR",
        "log_viewer.levels.critical": "CRITICAL",
        
        # Messages
        "log_viewer.messages.no_logs": "No log files found",
        "log_viewer.messages.logs_cleared": "Logs cleared",
        "log_viewer.errors.init_failed": "Error initializing log files: {error}",
        "log_viewer.errors.change_failed": "Error changing log file: {error}",
        
        # G-code Editor
        "gcode_editor": {
            "no_issues": "No issues",
            "no_issues_found": "No issues found",
            "error_count": "{count} error" if "{count}" == "1" else "{count} errors",
            "warning_count": "{count} warning" if "{count}" == "1" else "{count} warnings",
            "info_count": "{count} info" if "{count}" == "1" else "{count} info",
            "issue_line": "{icon} Line {line}: {message}",
            "validation_error": "Validation Error",
            "validation_warning": "Validation Warning",
            "validation_info": "Information",
            "save_changes": "Save Changes",
            "discard_changes": "Discard Changes",
            "unsaved_changes": "You have unsaved changes. Would you like to save them?"
        },

        # G-code Validator Translations
        "validation.severity.info": "Info",
        "validation.severity.warning": "Warning",
        "validation.severity.error": "Error",
        "validation.severity.critical": "Critical",
        
        "validation.error.invalid_syntax": "Invalid G-code syntax",
        "validation.error.invalid_parameter": "Invalid parameter value: {param}",
        "validation.error.processing_command": "Error processing command {command}: {error}",
        "validation.error.invalid_tool": "Invalid tool number: T{tool}",
        "validation.error.invalid_tool_selection": "Invalid tool selection: {command}",
        "validation.error.negative_feedrate": "Feedrate cannot be negative",
        "validation.error.axis_out_of_bounds": "{axis} position {value} is out of bounds (0-{max_pos})",
        "validation.error.invalid_fan_speed": "Fan speed {speed} is outside valid range (0-255)",
        
        "validation.warning.feedrate_exceeds_max": "Feedrate {feedrate} exceeds maximum of {max_feedrate}",
        "validation.warning.temp_out_of_range": "Extruder temperature {temp}°C is outside safe range ({min_temp}-{max_temp}°C)",
        "validation.warning.no_heated_bed": "Printer does not have a heated bed",
        "validation.warning.bed_temp_out_of_range": "Bed temperature {temp}°C is outside safe range ({min_temp}-{max_temp}°C)",
        "validation.warning.no_controllable_fan": "Printer does not have a controllable fan",
        "validation.warning.hotend_hot_fan_off": "Hotend is hot but part cooling fan is off",
        "validation.warning.hotend_hot_away_from_bed": "Hotend is hot but appears to be away from the print area",
        
        # Update checker
        "update_available": "Update Available",
        "new_version_available": "A new version of STL to G-Code is available!",
        "current_version": "Your version: {current_version}",
        "latest_version": "Latest version: {latest_version}",
        "download_update": "Download Update",
        "remind_me_later": "Remind Me Later",
        "skip_this_version": "Skip This Version",
        "checking_for_updates": "Checking for updates...",
        "up_to_date": "You are using the latest version of STL to G-Code.",
        "update_error": "Error checking for updates",
        "update_check_failed": "Failed to check for updates: {error}",
        "release_notes": "Release Notes",
        "download": "Download",
        "view_changes": "View Changes",
        "update_available_title": "Update Available",
        
        # Update Checker
        "updates.checking": "Checking for updates...",
        "updates.error.check_failed": "Failed to check for updates: {error}",
        "updates.error.connection": "Could not connect to the update server. Please check your internet connection.",
        "updates.error.invalid_response": "Received an invalid response from the update server.",
        "updates.available.title": "Update Available",
        "updates.available.message": "A new version {version} is available.\n\nWould you like to download it now?\n\nChanges in this version:\n{changelog}",
        "updates.available.download": "Download Update",
        "updates.available.later": "Remind Me Later",
        "updates.available.skip": "Skip This Version",
        "updates.latest.title": "Up to Date",
        "updates.latest.message": "You are using the latest version ({version}).",
        "updates.downloading": "Downloading update...",
        "updates.download.complete": "Download complete. The update will be installed when you restart the application.",
        "updates.download.failed": "Failed to download update: {error}",
        "updates.check.complete": "Update check complete.",
        "updates.check.force": "Force checking for updates...",
        "updates.check.offline": "Skipping update check (offline mode)",
        "updates.check.frequency": "Checking for updates every {hours} hours",
        "updates.check.last_checked": "Last checked: {time}",
        "updates.check.next_check": "Next check: {time}",
        "updates.check.manual": "Manual update check requested",
        
        # Worker-related translations
        "worker.error.unsupported_mesh_format": "Unsupported mesh format. Expected trimesh object or dictionary with 'vertices' key.",
        "worker.info.calculated_layers": "Calculated {layers} layers (z: {z_min:.2f}mm to {z_max:.2f}mm, height: {height:.2f}mm)",
        "worker.info.generation_cancelled": "G-code generation cancelled by user",
        "worker.status.loading_stl": "Loading STL... {progress:.1f}%",
        "worker.debug.stl_header": "STL header: {header}",
        "worker.debug.starting_triangle_iteration": "Starting triangle iteration...",
        "worker.debug.emitting_chunk": "Emitting chunk with {triangles} triangles, progress: {progress:.1f}%",
        "worker.info.loading_complete": "STL file loaded successfully",
        "worker.debug.loading_cancellation_requested": "STL loading cancellation requested",
        "worker.warning.no_stl_header": "STL processor is missing _header attribute",
        
        # STL Processor translations
        "stl_processor.binary_processing_complete": "Binary STL processing complete",
        "stl_processor.debug.triangle_info": "Processing triangle: normal={normal}, vertices={vertices}",
        
        "it": {
            # Worker translations
            "worker.status.loading_stl": "Caricamento STL... {progress:.1f}%",
            "worker.status.processing": "Elaborazione... {progress}%",
            "worker.status.complete": "Elaborazione completata",
            "worker.status.saving": "Salvataggio G-code...",
            "worker.status.saved": "G-code salvato con successo",
            "worker.status.failed": "Elaborazione fallita",
            "worker.info.loading_complete": "File STL caricato con successo",
            "worker.debug.stl_header": "Intestazione STL: {header}",
            "worker.debug.starting_triangle_iteration": "Avvio iterazione triangoli...",
            "worker.debug.emitting_chunk": "Invio blocco con {triangles} triangoli, avanzamento: {progress:.1f}%",
            "worker.debug.loading_cancellation_requested": "Annullamento del caricamento STL richiesto",
            "worker.warning.no_stl_header": "Il processore STL non ha l'attributo _header",
            
            # STL Processor translations
            "stl_processor.binary_processing_complete": "Elaborazione file STL binario completata",
            "stl_processor.debug.triangle_info": "Elaborazione triangolo: normale={normal}, vertici={vertices}"
        },
        
        # Progress module
        "progress": {
            "ui": {
                "loading": "Loading...",
                "loading_progress": "Loading: {progress}%"
            },
            "log": {
                "progress": "Loading progress: {progress}%"
            },
            "errors": {
                "invalid_progress_value": "Invalid progress value: {progress} - {error}",
                "update_error": "Error updating progress dialog: {error}",
                "reset_error": "Error resetting progress dialog: {error}"
            }
        },
        
        # Settings Dialog Translations
        "settings_dialog.title": "Impostazioni",
        
        # Tab names
        "settings_dialog.tabs.general": "Generale",
        "settings_dialog.tabs.path_optimization": "Ottimizzazione Percorso",
        "settings_dialog.tabs.infill": "Riempimento",
        "settings_dialog.tabs.advanced": "Avanzate",
        
        # Group box titles
        "settings_dialog.general.title": "Impostazioni Generali",
        "settings_dialog.path_optimization.title": "Impostazioni Ottimizzazione Percorso",
        "settings_dialog.infill.title": "Impostazioni Riempimento",
        "settings_dialog.advanced.title": "Impostazioni Avanzate",
        "settings_dialog.gcode.title": "G-code",
        
        # General settings
        "settings_dialog.general.layer_height": "Altezza Strato (mm):",
        "settings_dialog.general.print_speed": "Velocità Stampa (mm/s):",
        "settings_dialog.general.travel_speed": "Velocità Spostamento (mm/s):",
        "settings_dialog.general.retraction_length": "Lunghezza Ritrazione (mm):",
        
        # Path optimization settings
        "settings_dialog.path_optimization.enable": "Abilita Ottimizzazione Percorso:",
        "settings_dialog.path_optimization.enable_arcs": "Rilevamento Archi:",
        "settings_dialog.path_optimization.arc_tolerance": "Tolleranza Archi (mm):",
        "settings_dialog.path_optimization.min_arc_segments": "Segmenti Minimi Arco:",
        "settings_dialog.path_optimization.remove_redundant": "Rimuovi Movimenti Ridondanti:",
        "settings_dialog.path_optimization.combine_coincident": "Combina Movimenti Sovrapposti:",
        "settings_dialog.path_optimization.optimize_travel": "Ottimizza Spostamenti a Vuoto:",
        
        # Infill settings
        "settings_dialog.infill.density": "Densità (%):",
        "settings_dialog.infill.pattern": "Modello:",
        "settings_dialog.infill.patterns.grid": "Griglia",
        "settings_dialog.infill.patterns.lines": "Linee",
        "settings_dialog.infill.patterns.triangles": "Triangoli",
        "settings_dialog.infill.patterns.trihexagon": "Tri-esagonale",
        "settings_dialog.infill.patterns.cubic": "Cubico",
        "settings_dialog.infill.angle": "Angolo (gradi):",
        "settings_dialog.infill.enable_optimized": "Abilita Riempimento Ottimizzato:",
        "settings_dialog.infill.resolution": "Risoluzione (mm):",
        
        # Advanced settings
        "settings_dialog.advanced.extrusion_width": "Larghezza Estrusione (mm):",
        "settings_dialog.advanced.filament_diameter": "Diametro Filamento (mm):",
        "settings_dialog.advanced.first_layer_height": "Altezza Primo Strato (mm):",
        "settings_dialog.advanced.first_layer_speed": "Velocità Primo Strato (mm/s):",
        "settings_dialog.advanced.z_hop": "Sollevamento Z (mm):",
        "settings_dialog.advanced.skirt_line_count": "Numero Linee Gonna:",
        "settings_dialog.advanced.skirt_distance": "Distanza Gonna (mm):",
        "settings_dialog.advanced.temperature": "Nozzle Temperature (°C):",
        "settings_dialog.advanced.bed_temperature": "Bed Temperature (°C):",
        "settings_dialog.advanced.fan_speed": "Fan Speed (%):",
        "settings_dialog.advanced.fan_layer": "Fan Start Layer:",
        
        # G-code settings
        "settings_dialog.gcode.start": "G-code Iniziale:",
        "settings_dialog.gcode.end": "G-code Finale:",
        "settings_dialog.gcode.start_placeholder": "; G-code iniziale (inserito all'inizio del file)\nG28 ; Home assi\nG1 Z5 F5000 ; Solleva ugello\nM104 S{material_print_temperature} ; Imposta temperatura ugello\nM190 S{material_bed_temperature} ; Attendi temperatura piatto\nM109 S{material_print_temperature} ; Attendi temperatura ugello\nG92 E0 ; Azzera estrusore\nG1 E-1 F300 ; Ritrai leggermente\nG1 Z0.4 F3000 ; Solleva ugello\nG1 X3.2 F5000 ; Posizione iniziale\nG1 Y100.0 Z0.3 F1500.0 E15 ; Primo movimento\nG1 X3.2 Y20.2 Z0.3 F1500.0 E30 ; Secondo movimento\nG92 E0 ; Azzera estrusore\nG1 Z2.0 F3000 ; Solleva Z",
        "settings_dialog.gcode.end_placeholder": "; G-code finale\nM104 S0 ; Spegni ugello\nM140 S0 ; Spegni piatto\nG91 ; Posizionamento relativo\nG1 E-1 F300 ; Ritrai filamento\nG1 Z+5 E-5 F3000 ; Solleva e ritrai\nG90 ; Posizionamento assoluto\nG28 X0 ; Home asse X\nM84 ; Disabilita motori",
        
        # Reset confirmation
        "settings_dialog.reset_title": "Ripristina Impostazioni",
        "settings_dialog.reset_confirm": "Sei sicuro di voler ripristinare tutte le impostazioni ai valori predefiniti?",
        
        # Configuration
        "config.error_loading": "Errore durante il caricamento della configurazione: {error}",
        "config.error_saving": "Errore durante il salvataggio della configurazione: {error}",
        
        # About Dialog Translations
        "about.title": "Informazioni su STL to G-Code Converter",
        "about.app_name": "Convertitore STL in G-Code",
        "about.version": "Versione: {version}",
        "about.copyright": "(c) 2025 Nsfr750",
        "about.description": (
            "Un'applicazione avanzata per convertire file STL in G-code per la stampa 3D.\n\n"
            "Questo strumento offre funzionalità avanzate per la preparazione di modelli 3D e "
            "l'ottimizzazione del G-code per garantire stampe 3D di alta qualità."
        ),
        "about.system_info": "Informazioni di Sistema",
        "about.os": "Sistema Operativo: {os_name} {os_version}",
        "about.python": "Python: {python_version}",
        "about.qt": "Qt: {qt_version}",
        "about.pyqt": "PyQt: {pyqt_version}",
        "about.cpu": "CPU: {cpu_info}",
        "about.memory": "Memoria: {memory:.2f} GB",
        "about.gpu": "GPU: {gpu_info}",
        "about.buttons.github": "GitHub",
        "about.buttons.documentation": "Documentazione",
        "about.buttons.license": "Licenza",
        "about.buttons.close": "Chiudi",
        "about.buttons.check_updates": "Cerca Aggiornamenti",
        "about.links.website": "Sito Web",
        "about.links.issues": "Segnala Problemi",
        "about.links.donate": "Dona",
        "about.credits.title": "Crediti",
        "about.credits.developer": "Sviluppatore: {author}",
        "about.credits.contributors": "Collaboratori",
        "about.credits.libraries": "Librerie Utilizzate",
        "about.credits.licenses": "Open Source Licenses",
        
        # About Dialog - Additional Keys
        "about.urls.github": "https://github.com/Nsfr750/STL_to_G-Code",
        "about.urls.documentation": "https://github.com/Nsfr750/STL_to_G-Code/wiki",
        
        "about.license_title": "Informazioni sulla Licenza",
        "about.license": "Licenza Pubblica Generica GNU v3.0",
        "about.license_text": (
            "Questo programma è un software libero: puoi ridistribuirlo e/o modificarlo\n"
            "secondo i termini della GNU General Public License così come pubblicata dalla\n"
            "Free Software Foundation, sia la versione 3 della Licenza, o (a tua scelta)\n"
            "qualsiasi versione successiva.\n\n"
            "Questo programma è distribuito nella speranza che possa essere utile,\n"
            "ma SENZA ALCUNA GARANZIA; senza nemmeno la garanzia implicita di\n"
            "COMMERCIABILITÀ o IDONEITÀ PER UN PARTICOLARE SCOPO. Vedere la\n"
            "GNU General Public License per maggiori dettagli.\n\n"
            "Dovresti aver ricevuto una copia della GNU General Public License\n"
            "insieme a questo programma. In caso contrario, vedi <https://www.gnu.org/licenses/>."
        ),
        
        "about.update_error_title": "Errore Aggiornamento",
        "about.update_error_message": "Si è verificato un errore durante il controllo degli aggiornamenti: {error}",
        
        "about.cores": "Core CPU",
        "about.available": "disponibile",
        "about.error_loading_system_info": "Errore nel caricamento delle informazioni di sistema",
        
        # STL Loading
        "stl.loading.open_dialog_title": "Apri file STL",
        "stl.loading.file_filter": "File STL (*.stl)",
        "stl.loading.no_file_selected": "Nessun file selezionato",
        "stl.loading.file_not_found": "File non trovato: {file_path}",
        "stl.loading.operation_cancelled": "Operazione annullata dall'utente",
        "stl.loading.error_opening": "Errore durante l'apertura del file STL: {error}",
        "stl.loading.failed_to_open": "Impossibile aprire il file: {file_path}\n\nErrore: {error_msg}",
        "stl.loading.error_metadata": "Errore durante il recupero dei metadati STL: {error}",
        "stl.loading.large_file_title": "Avviso file di grandi dimensioni",
        "stl.loading.large_file_message": "Il file selezionato è di grandi dimensioni ({size_mb:.1f} MB). L'elaborazione potrebbe richiedere del tempo. Continuare?",
        "stl.loading.error_title": "Errore durante l'apertura del file",
        
        # Error Handling
        "error_handling.no_error_message": "Nessun messaggio di errore disponibile",
        "error_handling.error_dialog_title": "Errore",
        "error_handling.permission_denied": "Permesso negato durante il tentativo di {operation} '{file_name}'",
        "error_handling.file_not_found": "File non trovato: {file_name}",
        "error_handling.expected_file_found_dir": "Atteso un file ma trovata una cartella: {file_name}",
        "error_handling.file_in_use": "Impossibile {operation} '{file_name}': Il file è in uso da un altro processo",
        "error_handling.file_operation_error": "Errore {operation}ing file '{file_name}': {error}",
        "error_handling.default_warning_title": "Avviso",
        "error_handling.default_info_title": "Informazione",
        "error_handling.default_confirm_title": "Conferma",
        
        # G-code Loading
        "gcode.loading.open_dialog_title": "Apri file G-code",
        "gcode.loading.file_filter": "File G-code (*.gcode *.nc *.tap);;Tutti i file (*)",
        "gcode.loading.file_not_found": "File non trovato: {file_path}",
        "gcode.loading.large_file_detected": "Rilevato file G-code di grandi dimensioni: {size_mb:.2f}MB",
        "gcode.loading.large_file_title": "Avviso file di grandi dimensioni",
        "gcode.loading.large_file_message": "Questo file G-code è di {size_mb:.2f}MB. Il caricamento di file di grandi dimensioni potrebbe richiedere tempo e consumare molta memoria.\n\nVuoi continuare?",
        "gcode.loading.operation_canceled": "Operazione annullata",
        "gcode.loading.no_file_selected": "Nessun file selezionato",
        "gcode.loading.user_canceled": "L'utente ha annullato il caricamento del file di grandi dimensioni",
        "gcode.loading.loading_file": "Caricamento file G-code: {file_path}",
        "gcode.loading.success": "File G-code caricato con successo: {file_name} ({file_size} byte, {line_count} righe)",
        "gcode.loading.permission_denied": "Permesso negato durante l'accesso al file: {file_path}",
        "gcode.loading.io_error": "Errore durante la lettura del file: {file_path}",
        "gcode.loading.unexpected_error": "Errore imprevisto durante il caricamento del file: {file_path}",
        
        # G-code Optimizer
        "gcode_optimizer.error.optimized_infill": "Errore in generate_optimized_infill: {error}",
        "gcode_optimizer.error.invalid_command": "Comando G-code non valido: {command} alla riga {line_num}",
        "gcode_optimizer.error.missing_variable_start": "Variabile mancante nel G-code di inizio: {error}",
        "gcode_optimizer.error.invalid_start_gcode": "Errore nel G-code di inizio: {error}",
        "gcode_optimizer.error.unsupported_mesh_format": "Formato mesh non supportato. Previsto trimesh object o dictionary con chiave 'vertices'.",
        "gcode_optimizer.error.generating_gcode": "Errore durante la generazione del G-code: {error}",
        "gcode_optimizer.error.missing_variable_end": "Variabile mancante nel G-code di fine: {error}",
        "gcode_optimizer.error.invalid_end_gcode": "Errore nel G-code di fine: {error}",
        "gcode_optimizer.error.unsupported_mesh_with_faces": "Formato mesh non supportato. Previsto trimesh object o dictionary con chiavi 'vertices' e 'faces'.",
        "gcode_optimizer.error.no_face_info": "Impossibile determinare le informazioni sulle facce dalla mesh",
        
        # G-code Comments
        "gcode_optimizer.comment.custom_start_code": "--- G-code personalizzato di inizio ---",
        "gcode_optimizer.comment.end_start_code": "--- Fine del G-code personalizzato di inizio ---",
        "gcode_optimizer.comment.custom_end_code": "--- G-code personalizzato di fine ---",
        "gcode_optimizer.comment.end_end_code": "--- Fine del G-code personalizzato di fine ---",
        "gcode_optimizer.comment.layer_z": "--- Strato a Z={z} ---",
        "gcode_optimizer.comment.move_to_layer": "Sposta all'altezza dello strato",
        "gcode_optimizer.comment.infill_section": "--- Riempimento ---",
        "gcode_optimizer.comment.set_infill_speed": "Imposta velocità di riempimento",
        "gcode_optimizer.comment.move_to_start": "Sposta all'inizio",
        "gcode_optimizer.comment.draw_infill_line": "Disegna linea di riempimento",
        
        # Retraction Comments
        "gcode_optimizer.retract.retract": "ritrazione",
        "gcode_optimizer.retract.unretract": "estrusione",                

        # Markdown Viewer Translations
        "markdown_viewer_title": "Documentazione",
        "markdown_viewer_label_document": "Documento:",
        "markdown_viewer_button_close": "Chiudi",
        "markdown_viewer_error_file_not_found": "File non trovato: {filename}",
        "markdown_viewer_error_load_error": "Errore durante il caricamento di {filename}: {error}",
        "markdown_viewer_message_no_docs_title": "Nessuna Documentazione trovata",
        "markdown_viewer_message_no_docs_text": "Nessun file di documentazione trovato in directory 'docs'.",
    }
}
