#!/usr/bin/env bash
# =====================
# RED-BULLFROG v1.0.0 - Bash Installation Script
# =====================
set -euo pipefail

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
BOLD='\033[1m'
RESET='\033[0m'

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="${SCRIPT_DIR}/venv"
LOG_FILE="${SCRIPT_DIR}/install.log"

# ---------- LOGGING ----------
log()  { echo -e "${GREEN}[✅]${RESET} $*" | tee -a "$LOG_FILE"; }
warn() { echo -e "${YELLOW}[⚠️]${RESET} $*" | tee -a "$LOG_FILE"; }
err()  { echo -e "${RED}[❌]${RESET} $*" | tee -a "$LOG_FILE" >&2; }
info() { echo -e "${CYAN}[ℹ️]${RESET} $*" | tee -a "$LOG_FILE"; }

# ---------- DETECT OS ----------
detect_os() {
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        OS="linux"
        if command -v apt-get &>/dev/null; then
            PKG_MANAGER="apt"
        elif command -v yum &>/dev/null; then
            PKG_MANAGER="yum"
        elif command -v dnf &>/dev/null; then
            PKG_MANAGER="dnf"
        elif command -v pacman &>/dev/null; then
            PKG_MANAGER="pacman"
        elif command -v apk &>/dev/null; then
            PKG_MANAGER="apk"
        else
            PKG_MANAGER="unknown"
        fi
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        OS="macos"
        PKG_MANAGER="brew"
    elif [[ "$OSTYPE" == "msys" || "$OSTYPE" == "cygwin" ]]; then
        OS="windows"
        PKG_MANAGER="none"
    else
        OS="unknown"
        PKG_MANAGER="unknown"
    fi

    info "Detected OS: ${OS} | Package manager: ${PKG_MANAGER}"
}

# ---------- CHECK PYTHON ----------
check_python() {
    info "Checking Python installation..."

    if command -v python3 &>/dev/null; then
        PYTHON_BIN="python3"
    elif command -v python &>/dev/null; then
        PYTHON_BIN="python"
    else
        err "Python not found. Please install Python 3.8+ first."
        exit 1
    fi

    PY_VERSION=$($PYTHON_BIN --version 2>&1 | awk '{print $2}')
    info "Found Python ${PY_VERSION} (${PYTHON_BIN})"

    # Check version >= 3.8
    if ! $PYTHON_BIN -c 'import sys; sys.exit(0 if sys.version_info >= (3,8) else 1)'; then
        err "Python 3.8+ required. Found: ${PY_VERSION}"
        exit 1
    fi
    log "Python version OK"
}

# ---------- INSTALL SYSTEM PACKAGES ----------
install_system_packages() {
    info "Installing system packages..."

    case "$PKG_MANAGER" in
        apt)
            sudo apt-get update -qq
            sudo apt-get install -y -qq \
                python3-venv python3-dev python3-pip \
                build-essential libssl-dev libffi-dev \
                iputils-ping net-tools sqlite3 \
                tk-dev python3-tk scrot xdotool || true
            ;;
        yum|dnf)
            sudo $PKG_MANAGER install -y -q \
                python3-devel python3-pip \
                gcc openssl-devel libffi-devel \
                iputils net-tools sqlite \
                tk-devel python3-tkinter || true
            ;;
        pacman)
            sudo pacman -Sy --noconfirm --needed \
                python python-pip python-virtualenv \
                base-devel openssl libffi \
                iputils net-tools sqlite \
                tk scrot xdotool || true
            ;;
        apk)
            sudo apk add --no-cache \
                python3 py3-pip python3-dev \
                build-base openssl-dev libffi-dev \
                iputils net-tools sqlite \
                tk python3-tkinter scrot xdotool || true
            ;;
        brew)
            brew install python3 openssl libffi sqlite || true
            ;;
        *)
            warn "Unknown package manager. Skipping system package installation."
            ;;
    esac

    log "System packages installed (where available)"
}

# ---------- CREATE VENV ----------
create_venv() {
    info "Creating virtual environment at ${VENV_DIR}..."

    if [[ -d "$VENV_DIR" ]]; then
        warn "Virtual environment already exists. Skipping creation."
    else
        $PYTHON_BIN -m venv "$VENV_DIR"
        log "Virtual environment created"
    fi

    # Activate
    # shellcheck disable=SC1091
    source "${VENV_DIR}/bin/activate"
    log "Virtual environment activated"

    pip install --upgrade pip setuptools wheel --quiet
    log "pip upgraded"
}

# ---------- INSTALL PYTHON DEPS ----------
install_python_deps() {
    info "Installing Python dependencies..."

    if [[ ! -f "${SCRIPT_DIR}/requirements.txt" ]]; then
        err "requirements.txt not found in ${SCRIPT_DIR}"
        exit 1
    fi

    pip install -r "${SCRIPT_DIR}/requirements.txt" --quiet
    log "Python dependencies installed"
}

# ---------- VERIFY INSTALLATION ----------
verify_installation() {
    info "Verifying installation..."

    if [[ -f "${SCRIPT_DIR}/requirements-check.py" ]]; then
        if python "${SCRIPT_DIR}/requirements-check.py"; then
            log "Dependency check passed"
        else
            warn "Some optional dependencies are missing (tool still works)"
        fi
    else
        warn "requirements-check.py not found, skipping verification"
    fi
}

# ---------- CREATE LAUNCHER ----------
create_launcher() {
    info "Creating launcher script..."

    cat > "${SCRIPT_DIR}/run.sh" <<'EOF'
#!/usr/bin/env bash
# RED-BULLFROG launcher
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "${SCRIPT_DIR}/venv/bin/activate"
exec python "${SCRIPT_DIR}/red_bullfrog.py" "$@"
EOF
    chmod +x "${SCRIPT_DIR}/run.sh"
    log "Launcher created: ${SCRIPT_DIR}/run.sh"
}

# ---------- MAIN ----------
main() {
    echo -e "${BOLD}${CYAN}"
    echo "============================================================"
    echo "  🐸 RED-BULLFROG v1.0.0 - Installation"
    echo "============================================================"
    echo -e "${RESET}"

    : > "$LOG_FILE"

    detect_os
    check_python
    install_system_packages
    create_venv
    install_python_deps
    verify_installation
    create_launcher

    echo ""
    echo -e "${BOLD}${GREEN}============================================================${RESET}"
    echo -e "${BOLD}${GREEN}  ✅ Installation Complete!${RESET}"
    echo -e "${BOLD}${GREEN}============================================================${RESET}"
    echo ""
    echo -e "  ${CYAN}To run RED-BULLFROG:${RESET}"
    echo -e "    ${BOLD}./run.sh${RESET}"
    echo ""
    echo -e "  ${CYAN}Or manually:${RESET}"
    echo -e "    ${BOLD}source venv/bin/activate${RESET}"
    echo -e "    ${BOLD}python red_bullfrog.py${RESET}"
    echo ""
    echo -e "  ${CYAN}Install log:${RESET} ${LOG_FILE}"
    echo ""
}

main "$@"
