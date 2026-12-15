#!/usr/bin/env python3
"""
RED-BULLFROG v1.0.0 - Dependency Checker
Checks all required and optional dependencies, prints availability status.
"""

import sys
import importlib
import platform

# =====================
# COLOR CODES
# =====================
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
CYAN = '\033[96m'
BOLD = '\033[1m'
RESET = '\033[0m'

if platform.system().lower() == 'windows':
    GREEN = RED = YELLOW = CYAN = BOLD = RESET = ''

# =====================
# DEPENDENCY DEFINITIONS
# =====================
# (import_name, pip_package, required)
REQUIRED_DEPS = [
    ("requests",           "requests",              True),
    ("psutil",             "psutil",                True),
    ("json",               "stdlib",                False),
    ("sqlite3",            "stdlib",                False),
    ("socket",             "stdlib",                False),
    ("threading",          "stdlib",                False),
    ("subprocess",         "stdlib",                False),
    ("logging",            "stdlib",                False),
    ("ipaddress",          "stdlib",                False),
    ("hashlib",            "stdlib",                False),
    ("base64",             "stdlib",                False),
    ("uuid",               "stdlib",                False),
    ("struct",             "stdlib",                False),
    ("select",             "stdlib",                False),
    ("errno",              "stdlib",                False),
    ("ctypes",             "stdlib",                False),
    ("tempfile",           "stdlib",                False),
    ("zipfile",            "stdlib",                False),
    ("tarfile",            "stdlib",                False),
    ("csv",                "stdlib",                False),
    ("xml.etree.ElementTree", "stdlib",             False),
    ("pathlib",            "stdlib",                False),
    ("dataclasses",        "stdlib",                False),
    ("collections",        "stdlib",                False),
    ("datetime",           "stdlib",                False),
    ("enum",               "stdlib",                False),
    ("abc",                "stdlib",                False),
    ("contextlib",         "stdlib",                False),
    ("itertools",          "stdlib",                False),
    ("operator",           "stdlib",                False),
    ("functools",          "stdlib",                False),
    ("asyncio",            "stdlib",                False),
    ("queue",              "stdlib",                False),
    ("signal",             "stdlib",                False),
]

OPTIONAL_DEPS = [
    ("matplotlib",         "matplotlib",            False),
    ("numpy",              "numpy",                 False),
    ("seaborn",            "seaborn",               False),
    ("reportlab",          "reportlab",             False),
    ("pyautogui",          "pyautogui",             False),
    ("discord",            "discord.py",            False),
    ("telegram",           "python-telegram-bot",   False),
    ("slack_sdk",          "slack-sdk",             False),
    ("twilio",             "twilio",                False),
    ("google.oauth2",      "google-auth",           False),
    ("googleapiclient",    "google-api-python-client", False),
    ("flask",              "flask",                 False),
    ("flask_cors",         "flask-cors",            False),
]

# =====================
# CHECKER
# =====================
def check_import(import_name):
    """Try importing a module. Returns (available, error_message)."""
    try:
        importlib.import_module(import_name)
        return True, None
    except ImportError as e:
        return False, str(e)
    except Exception as e:
        return False, str(e)


def check_pip_version(package):
    """Get installed pip package version if available."""
    try:
        from importlib.metadata import version
        return version(package)
    except Exception:
        return None


def print_header(title):
    print(f"\n{BOLD}{CYAN}{'=' * 60}{RESET}")
    print(f"{BOLD}{CYAN}  {title}{RESET}")
    print(f"{BOLD}{CYAN}{'=' * 60}{RESET}")


def main():
    print(f"\n{BOLD}🐸 RED-BULLFROG v1.0.0 - Dependency Checker{RESET}")
    print(f"Python: {platform.python_version()} | Platform: {platform.system()} "
          f"{platform.release()}")
    print(f"Executable: {sys.executable}\n")

    missing_required = []
    missing_optional = []
    total_ok = 0
    total_missing = 0

    # ---------- REQUIRED ----------
    print_header("REQUIRED DEPENDENCIES")
    for import_name, pip_pkg, is_stdlib in REQUIRED_DEPS:
        if is_stdlib or pip_pkg == "stdlib":
            continue
        available, err = check_import(import_name)
        if available:
            ver = check_pip_version(pip_pkg)
            ver_str = f" (v{ver})" if ver else ""
            print(f"  {GREEN}✅{RESET} {import_name:<25} {pip_pkg}{ver_str}")
            total_ok += 1
        else:
            print(f"  {RED}❌{RESET} {import_name:<25} {pip_pkg}  -- {err}")
            missing_required.append((import_name, pip_pkg))
            total_missing += 1

    # ---------- OPTIONAL ----------
    print_header("OPTIONAL DEPENDENCIES")
    for import_name, pip_pkg, is_stdlib in OPTIONAL_DEPS:
        available, err = check_import(import_name)
        if available:
            ver = check_pip_version(pip_pkg)
            ver_str = f" (v{ver})" if ver else ""
            print(f"  {GREEN}✅{RESET} {import_name:<25} {pip_pkg}{ver_str}")
            total_ok += 1
        else:
            print(f"  {YELLOW}⚠️ {RESET} {import_name:<25} {pip_pkg}  -- not installed")
            missing_optional.append((import_name, pip_pkg))
            total_missing += 1

    # ---------- SUMMARY ----------
    print_header("SUMMARY")
    print(f"  Installed:  {GREEN}{total_ok}{RESET}")
    print(f"  Missing:    {RED if missing_required else YELLOW}{total_missing}{RESET}")

    if missing_required:
        print(f"\n{RED}{BOLD}Required packages missing:{RESET}")
        for _, pkg in missing_required:
            print(f"  pip install {pkg}")

        print(f"\n{BOLD}Install all required at once:{RESET}")
        print("  pip install " + " ".join(pkg for _, pkg in missing_required))

    if missing_optional:
        print(f"\n{YELLOW}Optional packages missing (tool works without them, "
              f"but some features disabled):{RESET}")
        for _, pkg in missing_optional:
            print(f"  pip install {pkg}")

        print(f"\n{BOLD}Install all optional at once:{RESET}")
        print("  pip install " + " ".join(pkg for _, pkg in missing_optional))

    # ---------- PLATFORM NOTES ----------
    print_header("PLATFORM NOTES")
    system = platform.system().lower()
    if system == "linux":
        print("  • pyautogui requires: sudo apt install python3-tk python3-dev scrot")
        print("  • For xdotool fallback: sudo apt install xdotool")
        print("  • For systemd-inhibit: part of systemd (usually pre-installed)")
    elif system == "darwin":
        print("  • caffeinate is built-in (used for keep-awake)")
        print("  • pyautogui may require accessibility permissions")
    elif system == "windows":
        print("  • pyautogui works out-of-the-box")
        print("  • Run as Administrator for best results")

    # ---------- EXIT CODE ----------
    if missing_required:
        print(f"\n{RED}{BOLD}❌ Dependency check FAILED - install required packages.{RESET}\n")
        return 1
    else:
        print(f"\n{GREEN}{BOLD}✅ All required dependencies are installed.{RESET}\n")
        return 0


if __name__ == "__main__":
    sys.exit(main())
