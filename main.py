"""
Entry point for the Antidetect Browser application.

This module initializes the application, sets up the main window,
and starts the event loop. If the GUI toolkit (PyQt6) is not
available (DLL/import errors), the script falls back to a simple
CLI mode that lists stored profiles and prints actionable
troubleshooting steps.
"""
# --- auto-relaunch using project's venv python (so user can run: python main.py) ---
import os
import sys
from pathlib import Path

project_root = Path(__file__).resolve().parent
venv_python = project_root / ".venv" / "Scripts" / "python.exe"

# Avoid infinite restart loop using env flag
if os.environ.get("ANTIDETECT_VENV_RELAUNCHED") != "1":
    try:
        if venv_python.exists():
            venv_exec = str(venv_python)
            current_exec = os.path.abspath(sys.executable)
            # compare normalized paths (case-insensitive on Windows)
            if os.path.abspath(venv_exec).lower() != current_exec.lower():
                print("Re-launching with virtualenv python:", venv_exec)
                os.environ["ANTIDETECT_VENV_RELAUNCHED"] = "1"
                os.execv(venv_exec, [venv_exec] + sys.argv)
    except Exception as _exc:
        # If relaunch fails, continue with current interpreter and show a hint
        print("Could not relaunch using .venv python (continuing):", _exc)


from pathlib import Path
import traceback

# ensure project root is on sys.path so "gui" package can be imported reliably
project_root = Path(__file__).resolve().parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

# DEBUG: Print sys.path and automation dir contents
print("[DEBUG] sys.path:")
for p in sys.path:
    print("   ", p)
try:
    print("[DEBUG] automation dir contents:", os.listdir(os.path.join(project_root, 'automation')))
except Exception as e:
    print("[DEBUG] Could not list automation dir:", e)

# Try to import GUI toolkit. If it fails, provide a CLI fallback.
gui_available = False
QApplication = None
MainWindow = None
Qt = None
try:
    from PyQt6.QtWidgets import QApplication
    from PyQt6.QtCore import Qt
    gui_available = True
except Exception as e_pyqt:
    print("WARNING: PyQt6 import failed:", e_pyqt)
    print("Attempting to continue in CLI fallback mode.")
    # don't exit here; CLI fallback below will run

if gui_available:
    try:
        from gui.main_window import MainWindow
    except ModuleNotFoundError as exc:
        print("ERROR: failed to import gui.main_window — missing dependency:")
        print("  ", exc)
        print()
        print("Install missing packages into the project's virtualenv (PowerShell):")
        print(f"  cd \"{project_root}\"")
        print("  & .venv\\Scripts\\pip.exe install -r requirements.txt")
        print("Or install the specific package reported above, for example:")
        print("  & .venv\\Scripts\\pip.exe install undetected-chromedriver")
        traceback.print_exc()
        sys.exit(1)
    except Exception:
        print("ERROR: failed to import gui.main_window")
        traceback.print_exc()
        sys.exit(1)


def _cli_list_profiles() -> None:
    """Simple CLI fallback: list profiles from the database."""
    try:
        from database.db import Database
    except Exception:
        print("ERROR: cannot import database module to list profiles.")
        traceback.print_exc()
        return
    db = Database()
    profiles = db.get_profiles()
    if not profiles:
        print("No profiles found.")
        return
    print("Profiles:")
    for p in profiles:
        print(f"  ID: {p.id} | Name: {p.name} | User Agent: {getattr(p, 'user_agent', '')}")


def _print_troubleshoot_instructions() -> None:
    print()
    print("Troubleshooting suggestions (Windows):")
    print(" - Run the app inside the project's virtualenv:")
    print(f"     cd \"{project_root}\"")
    print("     & .venv\\Scripts\\python.exe main.py")
    print(" - If PyQt6 installation failed with DLL errors, try reinstalling it in the venv:")
    print("     & .venv\\Scripts\\pip.exe install --upgrade pip setuptools wheel")
    print("     & .venv\\Scripts\\pip.exe install --force-reinstall --no-cache-dir PyQt6")
    print(" - If DLL load errors persist, install the Microsoft Visual C++ 2015-2022 Redistributable (x64).")
    print(" - If you prefer, you can try PySide6 instead of PyQt6:")
    print("     & .venv\\Scripts\\pip.exe install --force-reinstall --no-cache-dir PySide6")
    print()


def main() -> None:
    """Entrypoint: run GUI if available, otherwise CLI fallback."""
    if gui_available and QApplication is not None and MainWindow is not None:
        try:
            # Enable high DPI scaling for crisp rendering on retina/4K displays
            # PyQt6 handles this automatically, just set the policy
            if hasattr(Qt, 'HighDpiScaleFactorRoundingPolicy'):
                QApplication.setHighDpiScaleFactorRoundingPolicy(
                    Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
                )
            
            app = QApplication(sys.argv)
            window = MainWindow()
            window.show()
            sys.exit(app.exec())
        except Exception:
            print("ERROR: exception during application startup")
            traceback.print_exc()
            sys.exit(1)
    else:
        # CLI fallback mode
        print("Running in CLI fallback mode because PyQt6 is not available.")
        _cli_list_profiles()
        _print_troubleshoot_instructions()


if __name__ == "__main__":
    main()
