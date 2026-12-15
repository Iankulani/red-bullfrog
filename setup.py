#!/usr/bin/env python3
"""
RED-BULLFROG v1.0.0 - Python Setup Script
Handles environment setup, dependency installation, and configuration.
"""

import os
import sys
import subprocess
import platform
import shutil
from pathlib import Path

# =====================
# CONFIG
# =====================
SCRIPT_DIR = Path(__file__).parent.resolve()
VENV_DIR = SCRIPT_DIR / "venv"
REQUIREMENTS_FILE = SCRIPT_DIR / "requirements.txt"
CHECK_SCRIPT = SCRIPT_DIR / "requirements-check.py"
CONFIG_DIR = SCRIPT_DIR / ".red_bullfrog"

# Colors
GREEN = '\033[92m' if os.name != 'nt' else ''
RED = '\033[91m' if os.name != 'nt' else ''
YELLOW = '\033[93m' if os.name != 'nt' else ''
CYAN = '\033[96m' if os.name != 'nt' else ''
BOLD = '\033[1m' if os.name != 'nt' else ''
RESET = '\033[0m' if os.name != 'nt' else ''


def log(msg):
    print(f"{GREEN}[✅]{RESET} {msg}")


def warn(msg):
    print(f"{YELLOW}[⚠️]{RESET} {msg}")


def err(msg):
    print(f"{RED}[❌]{RESET} {msg}")


def info(msg):
    print(f"{CYAN}[ℹ️]{RESET} {msg}")


# =====================
# CHECKS
# =====================
def check_python_version():
    info("Checking Python version...")
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        err(f"Python 3.8+ required. Found: {sys.version}")
        return False
    log(f"Python {version.major}.{version.minor}.{version.micro} OK")
    return True


def check_requirements_file():
    info("Checking requirements.txt...")
    if not REQUIREMENTS_FILE.exists():
        err(f"requirements.txt not found at {REQUIREMENTS_FILE}")
        return False
    log("requirements.txt found")
    return True


def check_venv():
    info("Checking virtual environment...")
    if VENV_DIR.exists():
        warn(f"Virtual environment already exists at {VENV_DIR}")
        return True
    return False


# =====================
# SETUP
# =====================
def create_venv():
    info("Creating virtual environment...")
    try:
        subprocess.run(
            [sys.executable, "-m", "venv", str(VENV_DIR)],
            check=True,
            capture_output=True,
            text=True
        )
        log(f"Virtual environment created at {VENV_DIR}")
        return True
    except subprocess.CalledProcessError as e:
        err(f"Failed to create venv: {e.stderr}")
        return False


def get_venv_python():
    """Get path to python executable inside venv"""
    if platform.system().lower() == "windows":
        return VENV_DIR / "Scripts" / "python.exe"
    return VENV_DIR / "bin" / "python"


def get_venv_pip():
    """Get path to pip executable inside venv"""
    if platform.system().lower() == "windows":
        return VENV_DIR / "Scripts" / "pip.exe"
    return VENV_DIR / "bin" / "pip"


def upgrade_pip():
    info("Upgrading pip...")
    try:
        pip = get_venv_pip()
        subprocess.run(
            [str(pip), "install", "--upgrade", "pip", "setuptools", "wheel"],
            check=True,
            capture_output=True,
            text=True
        )
        log("pip upgraded")
        return True
    except subprocess.CalledProcessError as e:
        err(f"Failed to upgrade pip: {e.stderr}")
        return False


def install_dependencies():
    info("Installing Python dependencies...")
    try:
        pip = get_venv_pip()
        subprocess.run(
            [str(pip), "install", "-r", str(REQUIREMENTS_FILE)],
            check=True,
            capture_output=True,
            text=True
        )
        log("Python dependencies installed")
        return True
    except subprocess.CalledProcessError as e:
        err(f"Failed to install dependencies: {e.stderr}")
        return False


def verify_dependencies():
    info("Verifying dependencies...")
    if not CHECK_SCRIPT.exists():
        warn("requirements-check.py not found, skipping verification")
        return True

    try:
        python = get_venv_python()
        result = subprocess.run(
            [str(python), str(CHECK_SCRIPT)],
            capture_output=True,
            text=True
        )
        print(result.stdout)
        if result.returncode == 0:
            log("Dependency check passed")
            return True
        else:
            warn("Some required dependencies missing")
            return False
    except Exception as e:
        warn(f"Verification failed: {e}")
        return False


def create_config_dirs():
    info("Creating configuration directories...")
    dirs = [
        CONFIG_DIR,
        SCRIPT_DIR / "red_bullfrog_reports",
        SCRIPT_DIR / "red_bullfrog_temp",
    ]
    for d in dirs:
        d.mkdir(exist_ok=True)
    log("Configuration directories created")
    return True


def create_default_config():
    """Create default config if missing"""
    import json

    config_file = CONFIG_DIR / "config.json"
    if config_file.exists():
        info("Config file already exists, skipping")
        return True

    info("Creating default configuration...")
    default_config = {
        "discord": {"enabled": False, "token": "", "channel_id": ""},
        "telegram": {"enabled": False, "token": "", "channel_id": ""},
        "whatsapp": {"enabled": False, "channel_id": "", "additional_config": {}},
        "slack": {"enabled": False, "token": "", "channel_id": ""},
        "google_chat": {"enabled": False, "channel_id": "", "additional_config": {}},
        "web": {"enabled": True, "additional_config": {"host": "0.0.0.0", "port": 5000}},
        "keep_awake_enabled": True,
        "keep_awake_mode": "combined",
        "keep_awake_interval": 30,
        "auto_block_threshold": 5,
        "scan_timeout": 30,
        "max_traceroute_hops": 30,
        "monitoring_duration": 60,
        "report_format": "both",
        "generate_graphics": True,
        "monitored_ips": [],
        "alert_on_suspicious": True
    }

    with open(config_file, 'w', encoding='utf-8') as f:
        json.dump(default_config, f, indent=4)

    log(f"Default configuration created at {config_file}")
    return True


def create_launcher():
    """Create platform-specific launcher script"""
    info("Creating launcher...")

    if platform.system().lower() == "windows":
        launcher = SCRIPT_DIR / "run.bat"
        content = (
            '@echo off\n'
            f'call "{VENV_DIR}\\Scripts\\activate.bat"\n'
            f'python "{SCRIPT_DIR}\\red_bullfrog.py" %*\n'
        )
    else:
        launcher = SCRIPT_DIR / "run.sh"
        content = (
            '#!/usr/bin/env bash\n'
            'SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"\n'
            f'source "{VENV_DIR}/bin/activate"\n'
            f'exec python "{SCRIPT_DIR}/red_bullfrog.py" "$@"\n'
        )

    launcher.write_text(content, encoding='utf-8')

    if platform.system().lower() != "windows":
        os.chmod(launcher, 0o755)

    log(f"Launcher created: {launcher}")
    return True


def print_summary():
    print()
    print(f"{BOLD}{GREEN}{'=' * 60}{RESET}")
    print(f"{BOLD}{GREEN}  ✅ Setup Complete!{RESET}")
    print(f"{BOLD}{GREEN}{'=' * 60}{RESET}")
    print()
    print(f"  {CYAN}To run RED-BULLFROG:{RESET}")
    if platform.system().lower() == "windows":
        print(f"    {BOLD}run.bat{RESET}")
    else:
        print(f"    {BOLD}./run.sh{RESET}")
    print()
    print(f"  {CYAN}Or manually:{RESET}")
    if platform.system().lower() == "windows":
        print(f"    {BOLD}venv\\Scripts\\activate.bat{RESET}")
    else:
        print(f"    {BOLD}source venv/bin/activate{RESET}")
    print(f"    {BOLD}python red_bullfrog.py{RESET}")
    print()
    print(f"  {CYAN}Configuration:{RESET} {CONFIG_DIR / 'config.json'}")
    print()


# =====================
# MAIN
# =====================
def main():
    print(f"\n{BOLD}{CYAN}{'=' * 60}{RESET}")
    print(f"{BOLD}{CYAN}  🐸 RED-BULLFROG v1.0.0 - Setup{RESET}")
    print(f"{BOLD}{CYAN}{'=' * 60}{RESET}\n")

    # Checks
    if not check_python_version():
        sys.exit(1)

    if not check_requirements_file():
        sys.exit(1)

    # Venv
    if not check_venv():
        if not create_venv():
            sys.exit(1)
    else:
        log("Using existing virtual environment")

    # Dependencies
    if not upgrade_pip():
        sys.exit(1)

    if not install_dependencies():
        sys.exit(1)

    verify_dependencies()

    # Config
    create_config_dirs()
    create_default_config()
    create_launcher()

    print_summary()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n{YELLOW}Setup interrupted by user{RESET}")
        sys.exit(130)
    except Exception as e:
        err(f"Setup failed: {e}")
        sys.exit(1)
