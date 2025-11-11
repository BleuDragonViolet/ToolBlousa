#!/usr/bin/env python3
"""
ToolBlousa 0.2 - Modern Edition
"""

import sys, os, json, ast, subprocess
from pathlib import Path
from typing import List, Set
import importlib.util

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QFrame,
    QPushButton, QLabel, QLineEdit, QListWidget, QListWidgetItem, QPlainTextEdit,
    QFileDialog, QMessageBox, QDialog, QDialogButtonBox, QComboBox, QCheckBox, QSizePolicy
)
from PySide6.QtGui import QFont, QColor, QPalette
from PySide6.QtCore import Qt, QThread, Signal

# -----------------------
# Paths & persistence
# -----------------------
APP_NAME = "ToolBlousa"
DATA_DIR = Path.home() / f".{APP_NAME.lower()}"
DATA_DIR.mkdir(parents=True, exist_ok=True)
TOOLS_FILE = DATA_DIR / "tools.json"
CONFIG_FILE = DATA_DIR / "config.json"

DEFAULT_CONFIG = {
    "theme": "system",  # system, violet, blue, dark, light
    "admin": False,
    "autostart": False,
    "font": "Poppins"
}

def load_json(path: Path, default):
    try:
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        pass
    return default

def save_json(path: Path, data):
    try:
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        return True
    except Exception:
        return False

tools_store = load_json(TOOLS_FILE, [])
config_store = load_json(CONFIG_FILE, DEFAULT_CONFIG.copy())

# -----------------------
# Dependency parsing
# -----------------------
def extract_imported_modules(code: str) -> Set[str]:
    modules = set()
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return modules
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                modules.add(alias.name.split('.')[0])
        elif isinstance(node, ast.ImportFrom):
            if node.module and node.level == 0:
                modules.add(node.module.split('.')[0])
    return modules

def is_module_installed(name: str) -> bool:
    try:
        return importlib.util.find_spec(name) is not None
    except Exception:
        return False

_STD_LIB_COMMON = {
    "os", "sys", "math", "json", "time", "datetime", "re", "subprocess", "pathlib",
    "itertools", "functools", "threading", "multiprocessing", "http", "socket",
    "typing", "collections", "statistics", "hashlib", "random", "csv", "glob",
    "logging", "tempfile", "shutil", "inspect", "asyncio"
}

def _looks_like_stdlib(name: str) -> bool:
    return name in _STD_LIB_COMMON

# -----------------------
# Process Runner (Thread)
# -----------------------
class ProcessRunner(QThread):
    output_line = Signal(str)
    finished_signal = Signal(int)

    def __init__(self, cmd: List[str], cwd: str = None):
        super().__init__()
        self.cmd = cmd
        self.cwd = cwd

    def run(self):
        try:
            proc = subprocess.Popen(self.cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, cwd=self.cwd)
        except Exception as e:
            self.output_line.emit(f"Failed to start process: {e}\n")
            self.finished_signal.emit(-1)
            return
        for line in proc.stdout:
            self.output_line.emit(line)
        proc.wait()
        self.finished_signal.emit(proc.returncode)

# -----------------------
# Missing Dependencies Dialog
# -----------------------
class MissingDepsDialog(QDialog):
    def __init__(self, parent, missing: List[str]):
        super().__init__(parent)
        self.setWindowTitle("Dependencies required")
        self.setModal(True)
        self.missing = missing
        self.install = False
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout()
        layout.addWidget(QLabel("Les dépendances suivantes sont manquantes :"))
        for m in self.missing:
            layout.addWidget(QLabel(f"• {m}"))
        layout.addSpacing(6)
        layout.addWidget(QLabel("Souhaitez-vous les installer maintenant ?"))
        buttons = QDialogButtonBox()
        install_btn = buttons.addButton("Installer", QDialogButtonBox.AcceptRole)
        cancel_btn = buttons.addButton("Annuler", QDialogButtonBox.RejectRole)
        install_btn.clicked.connect(self._on_install)
        cancel_btn.clicked.connect(self._on_cancel)
        layout.addWidget(buttons)
        self.setLayout(layout)
        self.setMinimumWidth(400)

    def _on_install(self):
        self.install = True
        self.accept()

    def _on_cancel(self):
        self.install = False
        self.reject()

# -----------------------
# Main Window
# -----------------------
class MainWindow(QMainWindow):
    THEMES = {
        "system": None,
        "violet": {"bg": "#1a1a2e", "fg": "#e0d4f7", "sidebar": "#3a0ca3", "btn_bg": "#7209b7", "btn_fg": "#fff", "terminal": "#0a0a23"},
        "blue":   {"bg": "#0f1c3f", "fg": "#cce6ff", "sidebar": "#1a4f9c", "btn_bg": "#0077b6", "btn_fg": "#fff", "terminal": "#01041f"},
        "dark":   {"bg": "#000000", "fg": "#ffffff", "sidebar": "#111111", "btn_bg": "#222222", "btn_fg": "#fff", "terminal": "#050505"},
        "light":  {"bg": "#ffffff", "fg": "#000000", "sidebar": "#dddddd", "btn_bg": "#eeeeee", "btn_fg": "#000", "terminal": "#f0f0f0"}
    }

    def __init__(self):
        super().__init__()
        self.setWindowTitle(APP_NAME)
        self.resize(1200, 750)
        self.tools_list_widget = None
        self.current_runner = None
        self._setup_ui()
        self.apply_theme(config_store.get("theme","system"))

    # -----------------------
    # Theme & UI
    # -----------------------
    def apply_theme(self, theme_name: str):
        theme = self.THEMES.get(theme_name)
        if theme is None:
            palette = QApplication.palette()
            self.setPalette(palette)
            return
        pal = QPalette()
        pal.setColor(QPalette.Window, QColor(theme["bg"]))
        pal.setColor(QPalette.WindowText, QColor(theme["fg"]))
        pal.setColor(QPalette.Base, QColor(theme["bg"]))
        pal.setColor(QPalette.Text, QColor(theme["fg"]))
        pal.setColor(QPalette.Button, QColor(theme["btn_bg"]))
        pal.setColor(QPalette.ButtonText, QColor(theme["btn_fg"]))
        pal.setColor(QPalette.Highlight, QColor(theme["btn_bg"]))
        pal.setColor(QPalette.HighlightedText, QColor(theme["btn_fg"]))
        self.setPalette(pal)
        self.theme_colors = theme

    # -----------------------
    # Setup UI
    # -----------------------
    def _setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        h = QHBoxLayout(central)
        h.setContentsMargins(12,12,12,12)
        h.setSpacing(12)

        # Sidebar
        sidebar = QFrame()
        sidebar.setFixedWidth(260)
        side_layout = QVBoxLayout(sidebar)
        side_layout.setContentsMargins(12,12,12,12)
        side_layout.setSpacing(10)

        label_title = QLabel(APP_NAME)
        label_title.setFont(QFont(config_store.get("font","Poppins"),22,QFont.Bold))
        label_title.setAlignment(Qt.AlignCenter)
        side_layout.addWidget(label_title)

        self.btn_home = QPushButton("Accueil")
        self.btn_add = QPushButton("Ajouter un outil")
        self.btn_tools = QPushButton("Mes outils")
        self.btn_settings = QPushButton("Paramètres")
        for btn in [self.btn_home,self.btn_add,self.btn_tools,self.btn_settings]:
            btn.setMinimumHeight(50)
            btn.setFont(QFont(config_store.get("font","Poppins"),11,QFont.Bold))
        self.btn_home.clicked.connect(self.show_home)
        self.btn_add.clicked.connect(self.show_add_tool_page)
        self.btn_tools.clicked.connect(self.show_tools_page)
        self.btn_settings.clicked.connect(self.show_settings_page)

        side_layout.addWidget(self.btn_home)
        side_layout.addWidget(self.btn_add)
        side_layout.addWidget(self.btn_tools)
        side_layout.addWidget(self.btn_settings)
        side_layout.addStretch()
        h.addWidget(sidebar)

        # Main content
        main_frame = QWidget()
        main_layout = QVBoxLayout(main_frame)
        main_layout.setContentsMargins(0,0,0,0)
        main_layout.setSpacing(8)

        self.content_area = QFrame()
        self.content_layout = QVBoxLayout(self.content_area)
        self.content_layout.setContentsMargins(8,8,8,8)
        main_layout.addWidget(self.content_area,stretch=3)

        # Terminal
        term_frame = QFrame()
        term_layout = QVBoxLayout(term_frame)
        term_label = QLabel("Terminal")
        term_label.setFont(QFont(config_store.get("font","Poppins"),11,QFont.Bold))
        term_layout.addWidget(term_label)
        self.terminal = QPlainTextEdit()
        self.terminal.setReadOnly(True)
        self.terminal.setMaximumBlockCount(10000)
        term_layout.addWidget(self.terminal)
        main_layout.addWidget(term_frame,stretch=1)

        h.addWidget(main_frame,stretch=1)
        self.show_home()

        # -----------------------
    # Pages / Tools / Settings (suite)
    # -----------------------
    def clear_content(self):
        while self.content_layout.count():
            item = self.content_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

    def show_home(self):
        self.clear_content()
        lbl = QLabel("Bienvenue sur ToolBlousa !")
        lbl.setFont(QFont(config_store.get("font","Poppins"),16,QFont.Bold))
        lbl.setAlignment(Qt.AlignCenter)
        self.content_layout.addWidget(lbl)

    def show_add_tool_page(self):
        self.clear_content()
        lbl = QLabel("Ajouter un nouvel outil")
        lbl.setFont(QFont(config_store.get("font","Poppins"),14,QFont.Bold))
        self.content_layout.addWidget(lbl)

        self.input_name = QLineEdit()
        self.input_name.setPlaceholderText("Nom de l'outil")
        self.input_code = QPlainTextEdit()
        self.input_code.setPlaceholderText("# Code Python ici")

        self.content_layout.addWidget(QLabel("Nom"))
        self.content_layout.addWidget(self.input_name)
        self.content_layout.addWidget(QLabel("Code"))
        self.content_layout.addWidget(self.input_code)

        btn_add = QPushButton("Ajouter")
        btn_add.clicked.connect(self.on_add_tool_clicked)
        btn_import = QPushButton("Importer un .py")
        btn_import.clicked.connect(self.import_py_file)

        row = QHBoxLayout()
        row.addWidget(btn_add)
        row.addWidget(btn_import)
        self.content_layout.addLayout(row)

    def show_tools_page(self):
        self.clear_content()
        lbl = QLabel("Mes outils")
        lbl.setFont(QFont(config_store.get("font","Poppins"),14,QFont.Bold))
        self.content_layout.addWidget(lbl)

        self.input_search = QLineEdit()
        self.input_search.setPlaceholderText("Rechercher un outil...")
        self.input_search.textChanged.connect(self.filter_tools)
        self.content_layout.addWidget(self.input_search)

        self.tools_list_widget = QListWidget()
        self.tools_list_widget.itemActivated.connect(self.on_tool_doubleclick)
        self.content_layout.addWidget(self.tools_list_widget,stretch=1)
        self._populate_tools_list()

    def show_settings_page(self):
        self.clear_content()
        lbl = QLabel("Paramètres")
        lbl.setFont(QFont(config_store.get("font","Poppins"),14,QFont.Bold))
        self.content_layout.addWidget(lbl)

        # Theme
        self.combo_theme = QComboBox()
        self.combo_theme.addItems(["system","violet","blue","dark","light"])
        self.combo_theme.setCurrentText(config_store.get("theme","system"))
        self.content_layout.addWidget(QLabel("Thème"))
        self.content_layout.addWidget(self.combo_theme)

        # Mode Admin
        self.checkbox_admin = QCheckBox("Mode Admin")
        self.checkbox_admin.setChecked(config_store.get("admin",False))
        self.content_layout.addWidget(self.checkbox_admin)

        # Autostart
        self.checkbox_autostart = QCheckBox("Lancement automatique au démarrage")
        self.checkbox_autostart.setChecked(config_store.get("autostart",False))
        self.content_layout.addWidget(self.checkbox_autostart)

        # Font
        self.combo_font = QComboBox()
        self.combo_font.addItems(["Poppins","Sans Serif","Arial","Calibri","Times New Roman"])
        self.combo_font.setCurrentText(config_store.get("font","Poppins"))
        self.content_layout.addWidget(QLabel("Police"))
        self.content_layout.addWidget(self.combo_font)

        btn_save = QPushButton("Sauvegarder")
        btn_save.clicked.connect(self.save_settings)
        self.content_layout.addWidget(btn_save)

    def save_settings(self):
        config_store["theme"] = self.combo_theme.currentText()
        config_store["admin"] = self.checkbox_admin.isChecked()
        config_store["autostart"] = self.checkbox_autostart.isChecked()
        config_store["font"] = self.combo_font.currentText()
        save_json(CONFIG_FILE,config_store)
        self.apply_theme(config_store["theme"])
        QMessageBox.information(self,"Paramètres","Paramètres sauvegardés !")

    # -----------------------
    # Tools management
    # -----------------------
    def _load_tools(self):
        global tools_store
        tools_store = load_json(TOOLS_FILE, [])
        if hasattr(self, "tools_list_widget") and self.tools_list_widget:
            self._populate_tools_list()

    def _populate_tools_list(self):
        global tools_store
        if not hasattr(self, "tools_list_widget") or self.tools_list_widget is None:
            return
        self.tools_list_widget.clear()
        for t in tools_store:
            item = QListWidgetItem(t.get("name","<no name>"))
            item.setData(Qt.UserRole,t)
            self.tools_list_widget.addItem(item)

    def filter_tools(self, q: str):
        global tools_store
        if not hasattr(self, "tools_list_widget") or self.tools_list_widget is None:
            return
        q = q.strip().lower()
        self.tools_list_widget.clear()
        for t in tools_store:
            if q in t.get("name","").lower():
                item = QListWidgetItem(t.get("name"))
                item.setData(Qt.UserRole,t)
                self.tools_list_widget.addItem(item)

    def on_add_tool_clicked(self):
        global tools_store
        name = (self.input_name.text() or "").strip()
        code = (self.input_code.toPlainText() or "").strip()
        if not name or not code:
            QMessageBox.warning(self,"Validation","Le nom et le code sont requis.")
            return
        modules = extract_imported_modules(code)
        missing = [m for m in modules if not is_module_installed(m) and not _looks_like_stdlib(m)]
        if missing:
            dlg = MissingDepsDialog(self,missing)
            if dlg.exec():
                if dlg.install:
                    self._install_packages(missing)
                else:
                    QMessageBox.information(self,"Ajout annulé","Ajout annulé — dépendances non installées.")
                    return
            else:
                return
        tool = {"name":name,"code":code}
        tools_store.append(tool)
        save_json(TOOLS_FILE,tools_store)
        QMessageBox.information(self,"Ajouté",f"Outil '{name}' ajouté.")
        self.show_tools_page()

    def import_py_file(self):
        global tools_store
        path,_ = QFileDialog.getOpenFileName(self,"Importer un fichier Python",str(Path.home()),"Python Files (*.py)")
        if not path:
            return
        try:
            code = Path(path).read_text(encoding="utf-8")
        except Exception as e:
            QMessageBox.critical(self,"Erreur",f"Impossible de lire le fichier: {e}")
            return
        name = Path(path).stem
        modules = extract_imported_modules(code)
        missing = [m for m in modules if not is_module_installed(m) and not _looks_like_stdlib(m)]
        if missing:
            dlg = MissingDepsDialog(self,missing)
            if dlg.exec():
                if dlg.install:
                    self._install_packages(missing)
                else:
                    QMessageBox.information(self,"Import annulé","Import annulé — dépendances non installées.")
                    return
            else:
                return
        tool = {"name":name,"code":code}
        tools_store.append(tool)
        save_json(TOOLS_FILE,tools_store)
        QMessageBox.information(self,"Importé",f"Fichier importé en tant qu'outil '{name}'.")
        self._populate_tools_list()

    def on_tool_doubleclick(self, item: QListWidgetItem):
        tool = item.data(Qt.UserRole)
        dlg = QDialog(self)
        dlg.setWindowTitle(f"Outil: {tool.get('name')}")
        layout = QVBoxLayout()
        editor = QPlainTextEdit()
        editor.setPlainText(tool.get("code",""))
        layout.addWidget(editor)

        btn_run = QPushButton("Exécuter")
        btn_run.clicked.connect(lambda:self.prepare_and_run_code(editor.toPlainText()))
        btn_save = QPushButton("Sauvegarder")
        btn_save.clicked.connect(lambda:self.save_tool_overwrite(tool,editor.toPlainText()))
        btn_delete = QPushButton("Supprimer")
        btn_delete.clicked.connect(lambda:[self.delete_tool(tool), dlg.close()])

        row = QHBoxLayout()
        row.addWidget(btn_run)
        row.addWidget(btn_save)
        row.addWidget(btn_delete)
        layout.addLayout(row)
        dlg.setLayout(layout)
        dlg.resize(700,500)
        dlg.exec()

    def save_tool_overwrite(self, tool, new_code):
        global tools_store
        idx = -1
        for i,t in enumerate(tools_store):
            if t is tool or t.get("name")==tool.get("name"):
                idx = i
                break
        if idx>=0:
            tools_store[idx]["code"]=new_code
            save_json(TOOLS_FILE,tools_store)
            QMessageBox.information(self,"Sauvegardé","Outil mis à jour.")
        else:
            QMessageBox.warning(self,"Erreur","Impossible de sauvegarder (outil introuvable).")

    def delete_tool(self, tool):
        global tools_store
        if QMessageBox.question(self,"Confirmer",f"Supprimer '{tool.get('name')}' ?") != QMessageBox.Yes:
            return
        tools_store = [t for t in tools_store if t is not tool and t.get("name") != tool.get("name")]
        save_json(TOOLS_FILE,tools_store)
        QMessageBox.information(self,"Supprimé","Outil supprimé.")
        self.show_tools_page()

    # -----------------------
    # Code execution
    # -----------------------
    def prepare_and_run_code(self, code:str):
        tmp_file = DATA_DIR / "_tmp_exec_tool.py"
        tmp_file.write_text(code,encoding="utf-8")
        self.run_python_file(tmp_file)

    def run_python_file(self, path:Path):
        self.terminal.appendPlainText(f"Exécution: {path}\n")
        runner = ProcessRunner([sys.executable,str(path)])
        runner.output_line.connect(self.terminal.appendPlainText)
        runner.finished_signal.connect(lambda rc:self.terminal.appendPlainText(f"\nProcess exited ({rc})\n"))
        runner.start()
        self.current_runner = runner

    # -----------------------
    # Package installer
    # -----------------------
    def _install_packages(self, packages:List[str]):
        for pkg in packages:
            self.terminal.appendPlainText(f"Installation de {pkg} ...\n")
            proc = subprocess.run([sys.executable,"-m","pip","install",pkg], capture_output=True, text=True)
            self.terminal.appendPlainText(proc.stdout)
            if proc.stderr:
                self.terminal.appendPlainText(proc.stderr)


# -----------------------
# Run App
# -----------------------
if __name__=="__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
