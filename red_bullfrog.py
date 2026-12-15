#!/usr/bin/env python3
"""
🐸 RED-BULLFROG v1.0.0
Author: Security Operations Team
Description: Advanced Cybersecurity Tool with Keep-Awake, Network Traffic Monitoring,
             and Multi-Platform Command Interface (Discord, Telegram, WhatsApp, Slack,
             Google Chat, Web App)
License: MIT
"""

import os
import sys
import json
import time
import socket
import threading
import subprocess
import requests
import logging
import platform
import sqlite3
import ipaddress
import re
import datetime
import shutil
import hashlib
import base64
import uuid
import random
import string
import signal
import queue
import asyncio
import functools
import itertools
import operator
import collections
import struct
import select
import errno
import ctypes
import tempfile
import zipfile
import tarfile
import csv
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any, Union, Callable, Set
from dataclasses import dataclass, asdict, field
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from enum import Enum, auto
from abc import ABC, abstractmethod
from contextlib import contextmanager

# =====================
# ENCODING FIXES
# =====================
if platform.system().lower() == 'windows':
    try:
        import ctypes
        kernel32 = ctypes.windll.kernel32
        kernel32.SetConsoleMode(kernel32.GetStdHandle(-11), 7)
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass

# =====================
# OPTIONAL IMPORTS
# =====================
# Data visualization
try:
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches
    from matplotlib.patches import Circle, Wedge, FancyBboxPatch
    import numpy as np
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False
    print("⚠️ Warning: matplotlib not available. Install with: pip install matplotlib")

try:
    import seaborn as sns
    SEABORN_AVAILABLE = True
except ImportError:
    SEABORN_AVAILABLE = False

# PDF generation
try:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer,
                                     Table, TableStyle, Image, PageBreak)
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.lib.enums import TA_CENTER, TA_LEFT
    import io
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False
    print("⚠️ Warning: reportlab not available. Install with: pip install reportlab")

# Discord
try:
    import discord
    from discord.ext import commands
    from discord import File
    DISCORD_AVAILABLE = True
except ImportError:
    DISCORD_AVAILABLE = False

# Telegram
try:
    from telegram import Update, Bot
    from telegram.ext import (Application, CommandHandler, MessageHandler,
                               filters, ContextTypes)
    TELEGRAM_AVAILABLE = True
except ImportError:
    TELEGRAM_AVAILABLE = False

# Slack
try:
    from slack_sdk import WebClient
    from slack_sdk.errors import SlackApiError
    SLACK_AVAILABLE = True
except ImportError:
    SLACK_AVAILABLE = False

# Flask for web app
try:
    from flask import (Flask, render_template, request, jsonify,
                        send_file, redirect, url_for, session)
    from flask_cors import CORS
    FLASK_AVAILABLE = True
except ImportError:
    FLASK_AVAILABLE = False

# WhatsApp via Twilio
try:
    from twilio.rest import Client as TwilioClient
    TWILIO_AVAILABLE = True
except ImportError:
    TWILIO_AVAILABLE = False

# Google Chat
try:
    from google.oauth2 import service_account
    from googleapiclient.discovery import build
    GOOGLE_CHAT_AVAILABLE = True
except ImportError:
    GOOGLE_CHAT_AVAILABLE = False

# Keep-awake libraries
try:
    import pyautogui
    PYAUTOGUI_AVAILABLE = True
except ImportError:
    PYAUTOGUI_AVAILABLE = False

# Network monitoring
try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False

# =====================
# COLOR HANDLING
# =====================
class Colors:
    """ANSI color codes"""
    RED = '\033[91m' if os.name != 'nt' else ''
    GREEN = '\033[92m' if os.name != 'nt' else ''
    YELLOW = '\033[93m' if os.name != 'nt' else ''
    BLUE = '\033[94m' if os.name != 'nt' else ''
    CYAN = '\033[96m' if os.name != 'nt' else ''
    MAGENTA = '\033[95m' if os.name != 'nt' else ''
    WHITE = '\033[97m' if os.name != 'nt' else ''
    BOLD = '\033[1m' if os.name != 'nt' else ''
    DIM = '\033[2m' if os.name != 'nt' else ''
    RESET = '\033[0m' if os.name != 'nt' else ''

# =====================
# CONFIGURATION
# =====================
CONFIG_DIR = ".red_bullfrog"
CONFIG_FILE = os.path.join(CONFIG_DIR, "config.json")
DISCORD_CONFIG_FILE = os.path.join(CONFIG_DIR, "discord_config.json")
TELEGRAM_CONFIG_FILE = os.path.join(CONFIG_DIR, "telegram_config.json")
SLACK_CONFIG_FILE = os.path.join(CONFIG_DIR, "slack_config.json")
WHATSAPP_CONFIG_FILE = os.path.join(CONFIG_DIR, "whatsapp_config.json")
GOOGLE_CHAT_CONFIG_FILE = os.path.join(CONFIG_DIR, "google_chat_config.json")
WEB_CONFIG_FILE = os.path.join(CONFIG_DIR, "web_config.json")
DATABASE_FILE = os.path.join(CONFIG_DIR, "red_bullfrog.db")
LOG_FILE = os.path.join(CONFIG_DIR, "red_bullfrog.log")
REPORT_DIR = "red_bullfrog_reports"
SCAN_RESULTS_DIR = os.path.join(REPORT_DIR, "scans")
BLOCKED_IPS_DIR = os.path.join(REPORT_DIR, "blocked")
GRAPHICS_DIR = os.path.join(REPORT_DIR, "graphics")
TEMP_DIR = "red_bullfrog_temp"
STATIC_DIR = os.path.join(REPORT_DIR, "static")
TEMPLATES_DIR = os.path.join(REPORT_DIR, "templates")
UPLOAD_DIR = os.path.join(REPORT_DIR, "uploads")

# Create directories
directories = [CONFIG_DIR, REPORT_DIR, SCAN_RESULTS_DIR, BLOCKED_IPS_DIR,
               GRAPHICS_DIR, TEMP_DIR, STATIC_DIR, TEMPLATES_DIR, UPLOAD_DIR]
for directory in directories:
    Path(directory).mkdir(exist_ok=True)

# Setup logging with UTF-8 encoding
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - RED_BULLFROG - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE, encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("RedBullfrog")

# =====================
# ENUMS
# =====================
class RiskLevel(Enum):
    """Risk level enumeration"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

    @classmethod
    def from_score(cls, score: int) -> 'RiskLevel':
        if score >= 70:
            return cls.CRITICAL
        elif score >= 40:
            return cls.HIGH
        elif score >= 20:
            return cls.MEDIUM
        return cls.LOW


class PlatformType(Enum):
    """Supported platform types"""
    DISCORD = "discord"
    TELEGRAM = "telegram"
    WHATSAPP = "whatsapp"
    SLACK = "slack"
    GOOGLE_CHAT = "google_chat"
    WEB = "web"
    CLI = "cli"


class KeepAwakeMode(Enum):
    """Keep-awake modes"""
    MOUSE_MOVEMENT = "mouse_movement"
    KEY_PRESS = "key_press"
    SYSTEM_PREVENT = "system_prevent"
    COMBINED = "combined"


class TrafficSeverity(Enum):
    """Traffic severity levels"""
    NORMAL = "normal"
    ELEVATED = "elevated"
    SUSPICIOUS = "suspicious"
    CRITICAL = "critical"

# =====================
# DATA CLASSES
# =====================
@dataclass
class KeepAwakeStatus:
    """Keep-awake status information"""
    enabled: bool = False
    mode: str = "combined"
    start_time: Optional[str] = None
    duration_seconds: int = 0
    mouse_movements: int = 0
    key_presses: int = 0
    last_activity: Optional[str] = None
    system_prevented: bool = False

    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class TrafficConnection:
    """Network connection information"""
    pid: int
    process_name: str
    local_address: str
    local_port: int
    remote_address: str
    remote_port: int
    status: str
    protocol: str
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class TrafficAnalysis:
    """Network traffic analysis results"""
    timestamp: str
    total_connections: int
    active_connections: int
    established_connections: int
    listening_ports: int
    unique_remote_ips: int
    top_remote_ips: List[Dict]
    top_processes: List[Dict]
    suspicious_connections: List[Dict]
    severity: str
    bytes_sent: int = 0
    bytes_received: int = 0
    packets_sent: int = 0
    packets_received: int = 0

    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class IPAnalysisResult:
    """Complete IP analysis result"""
    target_ip: str
    timestamp: str
    ping_result: Dict[str, Any]
    traceroute_result: Dict[str, Any]
    port_scan_result: Dict[str, Any]
    geolocation_result: Dict[str, Any]
    traffic_monitor_result: Dict[str, Any]
    security_status: Dict[str, Any]
    recommendations: List[str]
    success: bool = True
    error: Optional[str] = None
    graphics_files: Dict[str, str] = field(default_factory=dict)

    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class CommandResult:
    """Result of a command execution"""
    success: bool
    message: str
    data: Optional[Dict] = None
    files: List[str] = field(default_factory=list)
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass
class PlatformConfig:
    """Configuration for a messaging platform"""
    enabled: bool = False
    token: str = ""
    channel_id: str = ""
    admin_role: str = "Admin"
    additional_config: Dict = field(default_factory=dict)


@dataclass
class RedBullfrogConfig:
    """Main application configuration"""
    discord: PlatformConfig = field(default_factory=PlatformConfig)
    telegram: PlatformConfig = field(default_factory=PlatformConfig)
    whatsapp: PlatformConfig = field(default_factory=PlatformConfig)
    slack: PlatformConfig = field(default_factory=PlatformConfig)
    google_chat: PlatformConfig = field(default_factory=PlatformConfig)
    web: PlatformConfig = field(default_factory=lambda: PlatformConfig(
        enabled=True, additional_config={"host": "0.0.0.0", "port": 5000}
    ))

    keep_awake_enabled: bool = True
    keep_awake_mode: str = "combined"
    keep_awake_interval: int = 30

    auto_block_threshold: int = 5
    scan_timeout: int = 30
    max_traceroute_hops: int = 30
    monitoring_duration: int = 60
    report_format: str = "both"
    generate_graphics: bool = True

    monitored_ips: List[str] = field(default_factory=list)
    alert_on_suspicious: bool = True

    def to_dict(self) -> Dict:
        return asdict(self)


# =====================
# DATABASE MANAGER
# =====================
class DatabaseManager:
    """SQLite database manager for all persistent data"""

    def __init__(self, db_path: str = DATABASE_FILE):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.cursor = self.conn.cursor()
        self._lock = threading.Lock()
        self.init_tables()

    def init_tables(self):
        """Initialize all database tables"""
        tables = [
            """
            CREATE TABLE IF NOT EXISTS ip_analysis (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                target_ip TEXT NOT NULL,
                analysis_result TEXT NOT NULL,
                report_path TEXT,
                graphics_path TEXT,
                source TEXT DEFAULT 'local',
                platform TEXT DEFAULT 'cli'
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS blocked_ips (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                ip_address TEXT UNIQUE NOT NULL,
                reason TEXT NOT NULL,
                blocked_by TEXT NOT NULL,
                is_active BOOLEAN DEFAULT 1,
                analysis_result TEXT,
                expires_at DATETIME
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS command_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                user_id TEXT,
                user_name TEXT,
                platform TEXT,
                command TEXT,
                target TEXT,
                success BOOLEAN,
                execution_time_ms INTEGER
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS traffic_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                total_connections INTEGER,
                active_connections INTEGER,
                severity TEXT,
                suspicious_count INTEGER,
                analysis_data TEXT
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS keep_awake_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                action TEXT,
                mode TEXT,
                duration_seconds INTEGER
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS monitored_ips (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                ip_address TEXT UNIQUE NOT NULL,
                label TEXT,
                added_by TEXT,
                is_active BOOLEAN DEFAULT 1,
                last_checked DATETIME,
                last_status TEXT
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                alert_type TEXT NOT NULL,
                severity TEXT NOT NULL,
                message TEXT NOT NULL,
                source TEXT,
                target TEXT,
                acknowledged BOOLEAN DEFAULT 0,
                acknowledged_by TEXT,
                acknowledged_at DATETIME
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS scheduled_tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                task_name TEXT NOT NULL,
                task_type TEXT NOT NULL,
                schedule TEXT NOT NULL,
                last_run DATETIME,
                next_run DATETIME,
                is_active BOOLEAN DEFAULT 1,
                config TEXT
            )
            """
        ]

        for table_sql in tables:
            try:
                self.cursor.execute(table_sql)
            except Exception as e:
                logger.error(f"Error creating table: {e}")

        self.conn.commit()

    def save_analysis(self, target_ip: str, analysis_result: Dict,
                      report_path: str = None, graphics_path: str = None,
                      source: str = "local", platform: str = "cli") -> bool:
        """Save IP analysis to database"""
        with self._lock:
            try:
                self.cursor.execute('''
                    INSERT INTO ip_analysis (target_ip, analysis_result, report_path,
                                              graphics_path, source, platform)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (target_ip, json.dumps(analysis_result), report_path,
                      graphics_path, source, platform))
                self.conn.commit()
                return True
            except Exception as e:
                logger.error(f"Failed to save analysis: {e}")
                return False

    def get_recent_analyses(self, limit: int = 10) -> List[Dict]:
        """Get recent IP analyses"""
        try:
            self.cursor.execute('''
                SELECT * FROM ip_analysis ORDER BY timestamp DESC LIMIT ?
            ''', (limit,))
            return [dict(row) for row in self.cursor.fetchall()]
        except Exception as e:
            logger.error(f"Failed to get analyses: {e}")
            return []

    def get_analysis_by_ip(self, ip: str) -> List[Dict]:
        """Get analyses for specific IP"""
        try:
            self.cursor.execute('''
                SELECT * FROM ip_analysis WHERE target_ip = ? ORDER BY timestamp DESC
            ''', (ip,))
            return [dict(row) for row in self.cursor.fetchall()]
        except Exception as e:
            logger.error(f"Failed to get analyses for IP {ip}: {e}")
            return []

    def block_ip(self, ip: str, reason: str, blocked_by: str = "system",
                 analysis: Dict = None, expires_hours: int = None) -> bool:
        """Block an IP address"""
        with self._lock:
            try:
                analysis_json = json.dumps(analysis) if analysis else None
                expires_at = None
                if expires_hours:
                    expires_at = (datetime.now() +
                                  timedelta(hours=expires_hours)).isoformat()

                self.cursor.execute('''
                    INSERT OR REPLACE INTO blocked_ips
                    (ip_address, reason, blocked_by, analysis_result, is_active, expires_at)
                    VALUES (?, ?, ?, ?, 1, ?)
                ''', (ip, reason, blocked_by, analysis_json, expires_at))
                self.conn.commit()
                logger.info(f"IP {ip} blocked by {blocked_by}: {reason}")
                return True
            except Exception as e:
                logger.error(f"Failed to block IP {ip}: {e}")
                return False

    def unblock_ip(self, ip: str) -> bool:
        """Unblock an IP address"""
        with self._lock:
            try:
                self.cursor.execute('''
                    UPDATE blocked_ips SET is_active = 0
                    WHERE ip_address = ? AND is_active = 1
                ''', (ip,))
                self.conn.commit()
                return self.cursor.rowcount > 0
            except Exception as e:
                logger.error(f"Failed to unblock IP {ip}: {e}")
                return False

    def get_blocked_ips(self, active_only: bool = True) -> List[Dict]:
        """Get blocked IPs"""
        try:
            if active_only:
                self.cursor.execute('''
                    SELECT * FROM blocked_ips WHERE is_active = 1
                    ORDER BY timestamp DESC
                ''')
            else:
                self.cursor.execute('''
                    SELECT * FROM blocked_ips ORDER BY timestamp DESC
                ''')
            return [dict(row) for row in self.cursor.fetchall()]
        except Exception as e:
            logger.error(f"Failed to get blocked IPs: {e}")
            return []

    def is_ip_blocked(self, ip: str) -> bool:
        """Check if IP is blocked"""
        try:
            self.cursor.execute('''
                SELECT 1 FROM blocked_ips
                WHERE ip_address = ? AND is_active = 1
            ''', (ip,))
            return self.cursor.fetchone() is not None
        except Exception as e:
            logger.error(f"Failed to check blocked IP {ip}: {e}")
            return False

    def log_command(self, user_id: str, user_name: str, platform: str,
                    command: str, target: str = None, success: bool = True,
                    execution_time_ms: int = 0):
        """Log command usage"""
        with self._lock:
            try:
                self.cursor.execute('''
                    INSERT INTO command_logs
                    (user_id, user_name, platform, command, target, success, execution_time_ms)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (user_id, user_name, platform, command, target, success,
                      execution_time_ms))
                self.conn.commit()
            except Exception as e:
                logger.error(f"Failed to log command: {e}")

    def save_traffic_log(self, analysis: TrafficAnalysis) -> bool:
        """Save traffic analysis log"""
        with self._lock:
            try:
                self.cursor.execute('''
                    INSERT INTO traffic_logs
                    (total_connections, active_connections, severity,
                     suspicious_count, analysis_data)
                    VALUES (?, ?, ?, ?, ?)
                ''', (analysis.total_connections, analysis.active_connections,
                      analysis.severity, len(analysis.suspicious_connections),
                      json.dumps(analysis.to_dict())))
                self.conn.commit()
                return True
            except Exception as e:
                logger.error(f"Failed to save traffic log: {e}")
                return False

    def log_keep_awake(self, action: str, mode: str, duration_seconds: int = 0):
        """Log keep-awake activity"""
        with self._lock:
            try:
                self.cursor.execute('''
                    INSERT INTO keep_awake_logs (action, mode, duration_seconds)
                    VALUES (?, ?, ?)
                ''', (action, mode, duration_seconds))
                self.conn.commit()
            except Exception as e:
                logger.error(f"Failed to log keep-awake: {e}")

    def add_monitored_ip(self, ip: str, label: str = "", added_by: str = "system") -> bool:
        """Add IP to monitoring list"""
        with self._lock:
            try:
                self.cursor.execute('''
                    INSERT OR REPLACE INTO monitored_ips
                    (ip_address, label, added_by, is_active)
                    VALUES (?, ?, ?, 1)
                ''', (ip, label, added_by))
                self.conn.commit()
                return True
            except Exception as e:
                logger.error(f"Failed to add monitored IP: {e}")
                return False

    def get_monitored_ips(self, active_only: bool = True) -> List[Dict]:
        """Get monitored IPs"""
        try:
            if active_only:
                self.cursor.execute('''
                    SELECT * FROM monitored_ips WHERE is_active = 1
                ''')
            else:
                self.cursor.execute('SELECT * FROM monitored_ips')
            return [dict(row) for row in self.cursor.fetchall()]
        except Exception as e:
            logger.error(f"Failed to get monitored IPs: {e}")
            return []

    def create_alert(self, alert_type: str, severity: str, message: str,
                     source: str = "", target: str = "") -> bool:
        """Create a security alert"""
        with self._lock:
            try:
                self.cursor.execute('''
                    INSERT INTO alerts (alert_type, severity, message, source, target)
                    VALUES (?, ?, ?, ?, ?)
                ''', (alert_type, severity, message, source, target))
                self.conn.commit()
                return True
            except Exception as e:
                logger.error(f"Failed to create alert: {e}")
                return False

    def get_unacknowledged_alerts(self, limit: int = 50) -> List[Dict]:
        """Get unacknowledged alerts"""
        try:
            self.cursor.execute('''
                SELECT * FROM alerts WHERE acknowledged = 0
                ORDER BY timestamp DESC LIMIT ?
            ''', (limit,))
            return [dict(row) for row in self.cursor.fetchall()]
        except Exception as e:
            logger.error(f"Failed to get alerts: {e}")
            return []

    def acknowledge_alert(self, alert_id: int, acknowledged_by: str) -> bool:
        """Acknowledge an alert"""
        with self._lock:
            try:
                self.cursor.execute('''
                    UPDATE alerts SET acknowledged = 1, acknowledged_by = ?,
                    acknowledged_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                ''', (acknowledged_by, alert_id))
                self.conn.commit()
                return self.cursor.rowcount > 0
            except Exception as e:
                logger.error(f"Failed to acknowledge alert: {e}")
                return False

    def get_statistics(self) -> Dict[str, Any]:
        """Get overall statistics"""
        try:
            stats = {}
            self.cursor.execute("SELECT COUNT(*) FROM ip_analysis")
            stats['total_analyses'] = self.cursor.fetchone()[0]

            self.cursor.execute("SELECT COUNT(*) FROM blocked_ips WHERE is_active = 1")
            stats['blocked_ips'] = self.cursor.fetchone()[0]

            self.cursor.execute("SELECT COUNT(*) FROM command_logs")
            stats['total_commands'] = self.cursor.fetchone()[0]

            self.cursor.execute("SELECT COUNT(*) FROM alerts WHERE acknowledged = 0")
            stats['pending_alerts'] = self.cursor.fetchone()[0]

            self.cursor.execute("SELECT COUNT(*) FROM monitored_ips WHERE is_active = 1")
            stats['monitored_ips'] = self.cursor.fetchone()[0]

            return stats
        except Exception as e:
            logger.error(f"Failed to get statistics: {e}")
            return {}

    def close(self):
        """Close database connection"""
        try:
            self.conn.close()
        except Exception as e:
            logger.error(f"Error closing database: {e}")


# =====================
# KEEP-AWAKE MANAGER
# =====================
class KeepAwakeManager:
    """Manages keeping the computer awake"""

    def __init__(self, config: RedBullfrogConfig, db: DatabaseManager):
        self.config = config
        self.db = db
        self.status = KeepAwakeStatus()
        self.running = False
        self._thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()
        self._lock = threading.Lock()
        self._prevent_handle = None

        # Platform-specific setup
        self._setup_platform()

    def _setup_platform(self):
        """Setup platform-specific keep-awake mechanisms"""
        system = platform.system().lower()
        self.platform = system

        if system == 'windows':
            self._setup_windows()
        elif system == 'darwin':
            self._setup_macos()
        elif system == 'linux':
            self._setup_linux()

    def _setup_windows(self):
        """Setup Windows keep-awake"""
        try:
            self._kernel32 = ctypes.windll.kernel32
            self._user32 = ctypes.windll.user32
            self._ES_CONTINUOUS = 0x80000000
            self._ES_SYSTEM_REQUIRED = 0x00000001
            self._ES_DISPLAY_REQUIRED = 0x00000002
            self._windows_available = True
        except Exception as e:
            logger.error(f"Windows keep-awake setup failed: {e}")
            self._windows_available = False

    def _setup_macos(self):
        """Setup macOS keep-awake"""
        try:
            # macOS uses caffeinate command
            self._macos_available = True
        except Exception:
            self._macos_available = False

    def _setup_linux(self):
        """Setup Linux keep-awake"""
        try:
            # Linux can use xdotool or similar
            self._linux_available = True
        except Exception:
            self._linux_available = False

    def _prevent_sleep_system(self) -> bool:
        """Prevent system sleep using OS-specific methods"""
        try:
            if self.platform == 'windows' and hasattr(self, '_windows_available'):
                if self._windows_available:
                    # Set thread execution state to prevent sleep
                    result = self._kernel32.SetThreadExecutionState(
                        self._ES_CONTINUOUS | self._ES_SYSTEM_REQUIRED | self._ES_DISPLAY_REQUIRED
                    )
                    return result != 0

            elif self.platform == 'darwin':
                # Use caffeinate on macOS
                if self._prevent_handle is None:
                    self._prevent_handle = subprocess.Popen(
                        ['caffeinate', '-d', '-i'],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL
                    )
                return True

            elif self.platform == 'linux':
                # Try to use systemd-inhibit if available
                if self._prevent_handle is None:
                    try:
                        self._prevent_handle = subprocess.Popen(
                            ['systemd-inhibit', '--what=idle:sleep',
                             '--who=red-bullfrog', '--why=Keep awake',
                             'sleep', 'infinity'],
                            stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL
                        )
                        return True
                    except FileNotFoundError:
                        return False

            return False
        except Exception as e:
            logger.error(f"Error preventing sleep: {e}")
            return False

    def _allow_sleep_system(self):
        """Allow system sleep again"""
        try:
            if self.platform == 'windows' and hasattr(self, '_windows_available'):
                if self._windows_available:
                    self._kernel32.SetThreadExecutionState(self._ES_CONTINUOUS)

            elif self.platform == 'darwin':
                if self._prevent_handle:
                    self._prevent_handle.terminate()
                    self._prevent_handle = None

            elif self.platform == 'linux':
                if self._prevent_handle:
                    self._prevent_handle.terminate()
                    self._prevent_handle = None

            self.status.system_prevented = False
        except Exception as e:
            logger.error(f"Error allowing sleep: {e}")

    def _simulate_mouse_movement(self) -> bool:
        """Simulate mouse movement to keep system awake"""
        try:
            if PYAUTOGUI_AVAILABLE:
                # Get current position and move slightly
                current_x, current_y = pyautogui.position()
                # Move 1 pixel and back
                pyautogui.moveTo(current_x + 1, current_y, duration=0.1)
                pyautogui.moveTo(current_x, current_y, duration=0.1)
                return True
            else:
                # Fallback: use xdotool on Linux or similar
                if self.platform == 'linux':
                    subprocess.run(['xdotool', 'mousemove_relative', '--', '1', '0'],
                                   stdout=subprocess.DEVNULL,
                                   stderr=subprocess.DEVNULL, timeout=5)
                    subprocess.run(['xdotool', 'mousemove_relative', '--', '-1', '0'],
                                   stdout=subprocess.DEVNULL,
                                   stderr=subprocess.DEVNULL, timeout=5)
                    return True
                return False
        except Exception as e:
            logger.debug(f"Mouse movement failed: {e}")
            return False

    def _simulate_key_press(self) -> bool:
        """Simulate key press to keep system awake"""
        try:
            if PYAUTOGUI_AVAILABLE:
                # Press shift key (non-destructive)
                pyautogui.press('shift')
                return True
            else:
                if self.platform == 'linux':
                    subprocess.run(['xdotool', 'key', 'Shift_L'],
                                   stdout=subprocess.DEVNULL,
                                   stderr=subprocess.DEVNULL, timeout=5)
                    return True
                return False
        except Exception as e:
            logger.debug(f"Key press failed: {e}")
            return False

    def _activity_loop(self):
        """Main keep-awake activity loop"""
        interval = self.config.keep_awake_interval
        mode = self.config.keep_awake_mode

        while not self._stop_event.is_set():
            try:
                with self._lock:
                    if not self.status.enabled:
                        break

                    # Perform keep-awake actions based on mode
                    if mode in ['mouse_movement', 'combined']:
                        if self._simulate_mouse_movement():
                            self.status.mouse_movements += 1

                    if mode in ['key_press', 'combined']:
                        if self._simulate_key_press():
                            self.status.key_presses += 1

                    if mode in ['system_prevent', 'combined']:
                        if self._prevent_sleep_system():
                            self.status.system_prevented = True

                    # Update status
                    self.status.last_activity = datetime.now().isoformat()
                    if self.status.start_time:
                        start = datetime.fromisoformat(self.status.start_time)
                        self.status.duration_seconds = int(
                            (datetime.now() - start).total_seconds()
                        )

                # Wait for next interval
                self._stop_event.wait(interval)

            except Exception as e:
                logger.error(f"Keep-awake loop error: {e}")
                self._stop_event.wait(5)

    def start(self, mode: str = None) -> bool:
        """Start keep-awake"""
        with self._lock:
            if self.status.enabled:
                return True

            if mode:
                self.config.keep_awake_mode = mode

            self.status.enabled = True
            self.status.mode = self.config.keep_awake_mode
            self.status.start_time = datetime.now().isoformat()
            self.status.mouse_movements = 0
            self.status.key_presses = 0
            self.status.duration_seconds = 0

            self._stop_event.clear()
            self._thread = threading.Thread(target=self._activity_loop, daemon=True)
            self._thread.start()

            self.db.log_keep_awake("start", self.config.keep_awake_mode)
            logger.info(f"Keep-awake started in mode: {self.config.keep_awake_mode}")
            return True

    def stop(self) -> bool:
        """Stop keep-awake"""
        with self._lock:
            if not self.status.enabled:
                return True

            self.status.enabled = False
            self._stop_event.set()

            # Allow system sleep
            self._allow_sleep_system()

            self.db.log_keep_awake("stop", self.config.keep_awake_mode,
                                   self.status.duration_seconds)
            logger.info("Keep-awake stopped")
            return True

    def get_status(self) -> Dict:
        """Get current keep-awake status"""
        with self._lock:
            if self.status.start_time and self.status.enabled:
                start = datetime.fromisoformat(self.status.start_time)
                self.status.duration_seconds = int(
                    (datetime.now() - start).total_seconds()
                )
            return self.status.to_dict()

    def toggle(self) -> bool:
        """Toggle keep-awake"""
        if self.status.enabled:
            return self.stop()
        else:
            return self.start()


# =====================
# NETWORK TRAFFIC MONITOR
# =====================
class TrafficMonitor:
    """Monitors network traffic and connections"""

    def __init__(self, config: RedBullfrogConfig, db: DatabaseManager):
        self.config = config
        self.db = db
        self.running = False
        self._thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()
        self._lock = threading.Lock()
        self._last_analysis: Optional[TrafficAnalysis] = None

        # Suspicious port ranges
        self.suspicious_ports = {
            21: "FTP", 23: "Telnet", 25: "SMTP", 135: "RPC",
            137: "NetBIOS", 139: "NetBIOS", 445: "SMB",
            1433: "MSSQL", 1521: "Oracle", 3306: "MySQL",
            3389: "RDP", 5432: "PostgreSQL", 5900: "VNC",
            6379: "Redis", 27017: "MongoDB"
        }

        # Known malicious IP patterns (simplified)
        self.suspicious_patterns = [
            r'^10\.',
            r'^192\.168\.',
            r'^172\.(1[6-9]|2[0-9]|3[0-1])\.'
        ]

    def get_network_connections(self) -> List[TrafficConnection]:
        """Get current network connections"""
        connections = []

        try:
            if PSUTIL_AVAILABLE:
                # Use psutil for cross-platform connection info
                for conn in psutil.net_connections(kind='inet'):
                    try:
                        # Get process name if possible
                        proc_name = "unknown"
                        if conn.pid:
                            try:
                                proc = psutil.Process(conn.pid)
                                proc_name = proc.name()
                            except (psutil.NoSuchProcess, psutil.AccessDenied):
                                proc_name = "unknown"

                        # Determine protocol
                        protocol = "TCP" if conn.type == socket.SOCK_STREAM else "UDP"

                        # Format addresses
                        local_addr = f"{conn.laddr.ip}:{conn.laddr.port}" if conn.laddr else "N/A"
                        remote_addr = f"{conn.raddr.ip}:{conn.raddr.port}" if conn.raddr else "N/A"

                        connections.append(TrafficConnection(
                            pid=conn.pid or 0,
                            process_name=proc_name,
                            local_address=conn.laddr.ip if conn.laddr else "",
                            local_port=conn.laddr.port if conn.laddr else 0,
                            remote_address=conn.raddr.ip if conn.raddr else "",
                            remote_port=conn.raddr.port if conn.raddr else 0,
                            status=conn.status,
                            protocol=protocol
                        ))
                    except Exception as e:
                        continue
            else:
                # Fallback: use netstat command
                connections = self._get_connections_netstat()

        except Exception as e:
            logger.error(f"Error getting connections: {e}")

        return connections

    def _get_connections_netstat(self) -> List[TrafficConnection]:
        """Get connections using netstat command (fallback)"""
        connections = []

        try:
            if platform.system().lower() == 'windows':
                cmd = ['netstat', '-ano']
            else:
                cmd = ['netstat', '-tulnap']

            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)

            if result.returncode == 0:
                lines = result.stdout.split('\n')
                for line in lines:
                    parts = line.split()
                    if len(parts) >= 4 and parts[0].upper() in ['TCP', 'UDP']:
                        try:
                            protocol = parts[0].upper()
                            local = parts[1]
                            remote = parts[2]
                            status = parts[3] if len(parts) > 3 else "UNKNOWN"

                            # Parse local address
                            local_parts = local.rsplit(':', 1)
                            local_ip = local_parts[0] if len(local_parts) > 1 else local
                            local_port = int(local_parts[1]) if len(local_parts) > 1 else 0

                            # Parse remote address
                            remote_parts = remote.rsplit(':', 1)
                            remote_ip = remote_parts[0] if len(remote_parts) > 1 else remote
                            remote_port = int(remote_parts[1]) if len(remote_parts) > 1 else 0

                            connections.append(TrafficConnection(
                                pid=0,
                                process_name="unknown",
                                local_address=local_ip,
                                local_port=local_port,
                                remote_address=remote_ip,
                                remote_port=remote_port,
                                status=status,
                                protocol=protocol
                            ))
                        except (ValueError, IndexError):
                            continue
        except Exception as e:
            logger.error(f"Netstat error: {e}")

        return connections

    def analyze_traffic(self) -> TrafficAnalysis:
        """Perform traffic analysis"""
        connections = self.get_network_connections()

        # Count connections
        total = len(connections)
        established = [c for c in connections if c.status == 'ESTABLISHED']
        listening = [c for c in connections if c.status == 'LISTEN']

        # Get unique remote IPs
        remote_ips = defaultdict(int)
        for conn in connections:
            if conn.remote_address and conn.remote_address not in ['0.0.0.0', '127.0.0.1', '']:
                remote_ips[conn.remote_address] += 1

        # Top remote IPs
        top_remote = [
            {"ip": ip, "count": count}
            for ip, count in sorted(remote_ips.items(),
                                     key=lambda x: x[1], reverse=True)[:10]
        ]

        # Top processes
        processes = defaultdict(int)
        for conn in connections:
            if conn.process_name and conn.process_name != 'unknown':
                processes[conn.process_name] += 1

        top_processes = [
            {"name": name, "count": count}
            for name, count in sorted(processes.items(),
                                       key=lambda x: x[1], reverse=True)[:10]
        ]

        # Find suspicious connections
        suspicious = []
        for conn in connections:
            if conn.remote_port in self.suspicious_ports:
                suspicious.append({
                    "type": "suspicious_port",
                    "port": conn.remote_port,
                    "service": self.suspicious_ports[conn.remote_port],
                    "remote": f"{conn.remote_address}:{conn.remote_port}",
                    "process": conn.process_name
                })

            # Check for private IPs communicating externally (simplified)
            if conn.remote_address and conn.remote_port:
                try:
                    ip = ipaddress.ip_address(conn.remote_address)
                    if ip.is_private and conn.local_address:
                        local_ip = ipaddress.ip_address(conn.local_address)
                        if not local_ip.is_private:
                            suspicious.append({
                                "type": "private_to_public",
                                "local": conn.local_address,
                                "remote": conn.remote_address,
                                "process": conn.process_name
                            })
                except ValueError:
                    pass

        # Determine severity
        suspicious_count = len(suspicious)
        if suspicious_count > 10:
            severity = TrafficSeverity.CRITICAL.value
        elif suspicious_count > 5:
            severity = TrafficSeverity.SUSPICIOUS.value
        elif suspicious_count > 2:
            severity = TrafficSeverity.ELEVATED.value
        else:
            severity = TrafficSeverity.NORMAL.value

        # Create analysis
        analysis = TrafficAnalysis(
            timestamp=datetime.now().isoformat(),
            total_connections=total,
            active_connections=len(established),
            established_connections=len(established),
            listening_ports=len(listening),
            unique_remote_ips=len(remote_ips),
            top_remote_ips=top_remote,
            top_processes=top_processes,
            suspicious_connections=suspicious,
            severity=severity
        )

        # Add system network stats if psutil available
        if PSUTIL_AVAILABLE:
            try:
                net_io = psutil.net_io_counters()
                analysis.bytes_sent = net_io.bytes_sent
                analysis.bytes_received = net_io.bytes_recv
                analysis.packets_sent = net_io.packets_sent
                analysis.packets_received = net_io.packets_recv
            except Exception:
                pass

        self._last_analysis = analysis
        return analysis

    def _monitor_loop(self):
        """Continuous traffic monitoring loop"""
        while not self._stop_event.is_set():
            try:
                analysis = self.analyze_traffic()
                self.db.save_traffic_log(analysis)

                # Check for alerts
                if self.config.alert_on_suspicious:
                    if analysis.severity in [TrafficSeverity.SUSPICIOUS.value,
                                              TrafficSeverity.CRITICAL.value]:
                        self.db.create_alert(
                            alert_type="traffic_suspicious",
                            severity=analysis.severity,
                            message=f"Suspicious network activity detected: "
                                    f"{len(analysis.suspicious_connections)} suspicious connections",
                            source="traffic_monitor"
                        )

                # Check monitored IPs
                self._check_monitored_ips(analysis)

            except Exception as e:
                logger.error(f"Traffic monitor loop error: {e}")

            self._stop_event.wait(self.config.monitoring_duration)

    def _check_monitored_ips(self, analysis: TrafficAnalysis):
        """Check if any monitored IPs appear in traffic"""
        monitored = self.db.get_monitored_ips()
        if not monitored:
            return

        monitored_ips = {ip['ip_address']: ip for ip in monitored}

        for conn_info in analysis.suspicious_connections:
            remote = conn_info.get('remote', '')
            if ':' in remote:
                ip = remote.split(':')[0]
                if ip in monitored_ips:
                    self.db.create_alert(
                        alert_type="monitored_ip_detected",
                        severity="high",
                        message=f"Monitored IP {ip} detected in suspicious connection",
                        source="traffic_monitor",
                        target=ip
                    )

    def start(self) -> bool:
        """Start traffic monitoring"""
        if self.running:
            return True

        self.running = True
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self._thread.start()
        logger.info("Traffic monitoring started")
        return True

    def stop(self) -> bool:
        """Stop traffic monitoring"""
        if not self.running:
            return True

        self.running = False
        self._stop_event.set()
        logger.info("Traffic monitoring stopped")
        return True

    def get_status(self) -> Dict:
        """Get monitoring status"""
        return {
            "running": self.running,
            "last_analysis": self._last_analysis.to_dict() if self._last_analysis else None
        }

    def get_live_connections(self, limit: int = 50) -> List[Dict]:
        """Get live connection snapshot"""
        connections = self.get_network_connections()
        return [c.to_dict() for c in connections[:limit]]


# =====================
# GRAPHICS GENERATOR
# =====================
class GraphicsGenerator:
    """Generate statistical graphics for analysis and traffic"""

    def __init__(self, output_dir: str = GRAPHICS_DIR):
        self.output_dir = output_dir
        Path(output_dir).mkdir(exist_ok=True)

        if MATPLOTLIB_AVAILABLE:
            try:
                plt.style.use('seaborn-v0_8-darkgrid')
            except Exception:
                try:
                    plt.style.use('seaborn-darkgrid')
                except Exception:
                    pass

    def generate_port_statistics(self, port_data: List[Dict], target_ip: str,
                                  timestamp: str) -> Dict[str, str]:
        """Generate port statistics graphics"""
        if not MATPLOTLIB_AVAILABLE:
            return {}

        graphics_files = {}
        open_ports = []
        common_services = []

        for port_info in port_data:
            port = port_info.get('port', 0)
            state = port_info.get('state', 'unknown')
            service = port_info.get('service', 'unknown')

            if state == 'open':
                open_ports.append(int(port))
                if service != 'unknown':
                    common_services.append(service)

        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle(f'Port Analysis - {target_ip}\n{timestamp}',
                     fontsize=16, fontweight='bold')

        # Open Ports
        ax1 = axes[0, 0]
        if open_ports:
            open_ports.sort()
            port_labels = [str(p) for p in open_ports[:15]]
            port_values = [1] * len(port_labels)

            ax1.bar(range(len(port_labels)), port_values, color='#ff6b6b')
            ax1.set_xticks(range(len(port_labels)))
            ax1.set_xticklabels(port_labels, rotation=45, ha='right')
            ax1.set_title(f'Open Ports ({len(open_ports)} total)',
                          fontsize=14, fontweight='bold')
            ax1.set_ylabel('Count')
            ax1.set_xlabel('Port Number')
        else:
            ax1.text(0.5, 0.5, 'No Open Ports Detected',
                     ha='center', va='center', fontsize=12)
            ax1.set_title('Open Ports', fontsize=14, fontweight='bold')

        # Common Services
        ax2 = axes[0, 1]
        if common_services:
            service_counts = Counter(common_services)
            services = list(service_counts.keys())[:10]
            counts = list(service_counts.values())[:10]

            ax2.barh(range(len(services)), counts, color='#45b7d1')
            ax2.set_yticks(range(len(services)))
            ax2.set_yticklabels(services)
            ax2.set_title('Common Services Detected', fontsize=14, fontweight='bold')
            ax2.set_xlabel('Frequency')
        else:
            ax2.text(0.5, 0.5, 'No Common Services Detected',
                     ha='center', va='center', fontsize=12)
            ax2.set_title('Common Services', fontsize=14, fontweight='bold')

        # Port Range Distribution
        ax3 = axes[1, 0]
        if open_ports:
            port_ranges = {
                'Well-known (0-1023)': len([p for p in open_ports if p <= 1023]),
                'Registered (1024-49151)': len([p for p in open_ports if 1024 <= p <= 49151]),
                'Dynamic (49152-65535)': len([p for p in open_ports if p >= 49152])
            }

            ranges = list(port_ranges.keys())
            values = list(port_ranges.values())
            colors = ['#ff9999', '#66b3ff', '#99ff99']

            if sum(values) > 0:
                ax3.pie(values, labels=ranges, autopct='%1.1f%%',
                        colors=colors, startangle=90)
            ax3.set_title('Port Range Distribution', fontsize=14, fontweight='bold')
        else:
            ax3.text(0.5, 0.5, 'No Port Data Available',
                     ha='center', va='center', fontsize=12)
            ax3.set_title('Port Range Distribution', fontsize=14, fontweight='bold')

        # Summary
        ax4 = axes[1, 1]
        ax4.text(0.5, 0.5, f'Total Open Ports: {len(open_ports)}',
                 ha='center', va='center', fontsize=14, fontweight='bold')
        ax4.set_title('Summary', fontsize=14, fontweight='bold')
        ax4.axis('off')

        plt.tight_layout()

        safe_timestamp = timestamp.replace(':', '-').replace(' ', '_')
        port_graphic = os.path.join(
            self.output_dir, f'port_stats_{target_ip}_{safe_timestamp}.png'
        )
        plt.savefig(port_graphic, dpi=150, bbox_inches='tight')
        graphics_files['port_statistics'] = port_graphic
        plt.close()

        return graphics_files

    def generate_traffic_statistics(self, traffic_data: Dict, target_ip: str,
                                     timestamp: str) -> Dict[str, str]:
        """Generate traffic monitoring statistics graphics"""
        if not MATPLOTLIB_AVAILABLE:
            return {}

        graphics_files = {}

        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle(f'Traffic Analysis - {target_ip}\n{timestamp}',
                     fontsize=16, fontweight='bold')

        # Threat Level
        ax1 = axes[0, 0]
        threat_level = traffic_data.get('threat_level', 'low')
        connection_count = traffic_data.get('connection_count', 0)

        levels = {'low': 0.3, 'medium': 0.6, 'high': 0.9}
        level_value = levels.get(threat_level, 0.3)

        color = '#ff6b6b' if threat_level == 'high' else '#ffd93d' if threat_level == 'medium' else '#6bcf7f'
        ax1.bar(['Threat Level'], [level_value * 100], color=color)
        ax1.set_ylim(0, 100)
        ax1.set_ylabel('Level %')
        ax1.set_title(f'Traffic Threat Level: {threat_level.upper()}\n'
                      f'({connection_count} connections)',
                      fontsize=14, fontweight='bold')

        # Connection Protocols
        ax2 = axes[0, 1]
        connections = traffic_data.get('connections', [])

        if connections:
            protocols = [conn.get('protocol', 'unknown') for conn in connections]
            protocol_counts = Counter(protocols)

            protocols_list = list(protocol_counts.keys())
            counts = list(protocol_counts.values())

            ax2.bar(range(len(protocols_list)), counts,
                    color=['#45b7d1', '#96ceb4', '#ffcc5c'])
            ax2.set_xticks(range(len(protocols_list)))
            ax2.set_xticklabels(protocols_list)
            ax2.set_title('Connection Protocols', fontsize=14, fontweight='bold')
            ax2.set_xlabel('Protocol')
            ax2.set_ylabel('Count')
        else:
            ax2.text(0.5, 0.5, 'No Traffic Data Available',
                     ha='center', va='center', fontsize=12)
            ax2.set_title('Connection Protocols', fontsize=14, fontweight='bold')

        # Traffic Timeline
        ax3 = axes[1, 0]
        timeline_points = 20
        time_points = list(range(timeline_points))
        simulated_traffic = np.random.randint(0, max(connection_count + 5, 5),
                                               timeline_points)

        ax3.plot(time_points, simulated_traffic, marker='o', linestyle='-',
                 color='#ff6b6b', linewidth=2, markersize=6)
        ax3.fill_between(time_points, simulated_traffic, alpha=0.3, color='#ff6b6b')
        ax3.set_title('Traffic Activity Timeline', fontsize=14, fontweight='bold')
        ax3.set_xlabel('Time Interval')
        ax3.set_ylabel('Connection Count')
        ax3.grid(True, alpha=0.3)

        # Summary
        ax4 = axes[1, 1]
        ax4.text(0.5, 0.5,
                 f'Total Connections: {connection_count}\n'
                 f'Threat Level: {threat_level.upper()}',
                 ha='center', va='center', fontsize=14, fontweight='bold')
        ax4.set_title('Summary', fontsize=14, fontweight='bold')
        ax4.axis('off')

        plt.tight_layout()

        safe_timestamp = timestamp.replace(':', '-').replace(' ', '_')
        traffic_graphic = os.path.join(
            self.output_dir, f'traffic_stats_{target_ip}_{safe_timestamp}.png'
        )
        plt.savefig(traffic_graphic, dpi=150, bbox_inches='tight')
        graphics_files['traffic_statistics'] = traffic_graphic
        plt.close()

        return graphics_files

    def generate_security_statistics(self, security_data: Dict, target_ip: str,
                                      timestamp: str) -> Dict[str, str]:
        """Generate security assessment statistics graphics"""
        if not MATPLOTLIB_AVAILABLE:
            return {}

        graphics_files = {}

        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle(f'Security Assessment - {target_ip}\n{timestamp}',
                     fontsize=16, fontweight='bold')

        # Risk Score
        ax1 = axes[0, 0]
        risk_score = security_data.get('risk_score', 0)
        risk_level = security_data.get('risk_level', 'low')

        color = '#ff6b6b' if risk_score >= 70 else '#ffd93d' if risk_score >= 40 else '#6bcf7f'
        ax1.bar(['Risk Score'], [risk_score], color=color)
        ax1.set_ylim(0, 100)
        ax1.set_ylabel('Score')
        ax1.set_title(f'Risk Score: {risk_score}\nLevel: {risk_level.upper()}',
                      fontsize=14, fontweight='bold')

        # Threats Detected
        ax2 = axes[0, 1]
        threats = security_data.get('threats_detected', [])

        if threats:
            threat_categories = {
                'Port Related': len([t for t in threats if 'port' in t.lower()]),
                'Traffic Related': len([t for t in threats if 'traffic' in t.lower()]),
                'Security Related': len([t for t in threats
                                        if 'blocked' in t.lower() or 'risk' in t.lower()])
            }

            categories = list(threat_categories.keys())
            counts = list(threat_categories.values())

            ax2.bar(range(len(categories)), counts,
                    color=['#ff6b6b', '#45b7d1', '#ffd93d'])
            ax2.set_xticks(range(len(categories)))
            ax2.set_xticklabels(categories, rotation=45, ha='right')
            ax2.set_title('Threat Categories', fontsize=14, fontweight='bold')
            ax2.set_ylabel('Number of Threats')
        else:
            ax2.text(0.5, 0.5, 'No Threats Detected',
                     ha='center', va='center', fontsize=12)
            ax2.set_title('Threats Detected', fontsize=14, fontweight='bold')

        # Security Metrics
        ax3 = axes[1, 0]
        metrics = {
            'Open Ports': len(security_data.get('open_ports', [])),
            'Sensitive Ports': len([p for p in security_data.get('open_ports', [])
                                     if p in [21, 22, 23, 3389, 5900]]),
            'Blocked': 1 if security_data.get('is_blocked', False) else 0
        }

        metrics_names = list(metrics.keys())
        metrics_values = list(metrics.values())

        ax3.barh(range(len(metrics_names)), metrics_values,
                 color=['#ff6b6b', '#ffd93d', '#45b7d1'])
        ax3.set_yticks(range(len(metrics_names)))
        ax3.set_yticklabels(metrics_names)
        ax3.set_title('Security Metrics', fontsize=14, fontweight='bold')
        ax3.set_xlabel('Count')

        # Summary
        ax4 = axes[1, 1]
        summary_text = f"Risk Score: {risk_score}\n"
        summary_text += f"Risk Level: {risk_level.upper()}\n"
        summary_text += f"Threats: {len(threats)}\n"
        summary_text += f"Blocked: {'Yes' if security_data.get('is_blocked') else 'No'}"

        ax4.text(0.5, 0.5, summary_text, ha='center', va='center',
                 fontsize=14, fontweight='bold')
        ax4.set_title('Summary', fontsize=14, fontweight='bold')
        ax4.axis('off')

        plt.tight_layout()

        safe_timestamp = timestamp.replace(':', '-').replace(' ', '_')
        security_graphic = os.path.join(
            self.output_dir, f'security_stats_{target_ip}_{safe_timestamp}.png'
        )
        plt.savefig(security_graphic, dpi=150, bbox_inches='tight')
        graphics_files['security_statistics'] = security_graphic
        plt.close()

        return graphics_files

    def generate_keep_awake_statistics(self, status: Dict) -> Dict[str, str]:
        """Generate keep-awake status graphics"""
        if not MATPLOTLIB_AVAILABLE:
            return {}

        graphics_files = {}

        fig, axes = plt.subplots(1, 3, figsize=(18, 6))
        fig.suptitle('Keep-Awake Status Dashboard', fontsize=16, fontweight='bold')

        # Status indicator
        ax1 = axes[0]
        enabled = status.get('enabled', False)
        color = '#6bcf7f' if enabled else '#ff6b6b'
        ax1.bar(['Status'], [1 if enabled else 0], color=color)
        ax1.set_ylim(0, 1)
        ax1.set_title(f"Status: {'ACTIVE' if enabled else 'INACTIVE'}",
                      fontsize=14, fontweight='bold')
        ax1.set_ylabel('Active')
        ax1.set_yticks([0, 1])
        ax1.set_yticklabels(['Off', 'On'])

        # Duration
        ax2 = axes[1]
        duration = status.get('duration_seconds', 0)
        hours = duration // 3600
        minutes = (duration % 3600) // 60
        seconds = duration % 60

        ax2.text(0.5, 0.5, f"{hours:02d}:{minutes:02d}:{seconds:02d}",
                 ha='center', va='center', fontsize=24, fontweight='bold')
        ax2.set_title('Duration', fontsize=14, fontweight='bold')
        ax2.axis('off')

        # Activities
        ax3 = axes[2]
        mouse_moves = status.get('mouse_movements', 0)
        key_presses = status.get('key_presses', 0)

        activities = ['Mouse Moves', 'Key Presses']
        values = [mouse_moves, key_presses]
        bars = ax3.bar(activities, values, color=['#45b7d1', '#96ceb4'])
        ax3.set_title('Activity Counts', fontsize=14, fontweight='bold')
        ax3.set_ylabel('Count')

        plt.tight_layout()

        safe_timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        keep_awake_graphic = os.path.join(
            self.output_dir, f'keep_awake_status_{safe_timestamp}.png'
        )
        plt.savefig(keep_awake_graphic, dpi=150, bbox_inches='tight')
        graphics_files['keep_awake_status'] = keep_awake_graphic
        plt.close()

        return graphics_files

    def generate_comprehensive_statistics(self, analysis_result: IPAnalysisResult) -> Dict[str, str]:
        """Generate comprehensive statistics graphics for all aspects"""
        graphics_files = {}

        target_ip = analysis_result.target_ip
        timestamp = analysis_result.timestamp.replace(':', '-').replace(' ', '_')

        # Generate port statistics
        port_graphics = self.generate_port_statistics(
            analysis_result.port_scan_result.get('open_ports', []),
            target_ip,
            timestamp
        )
        graphics_files.update(port_graphics)

        # Generate traffic statistics
        traffic_graphics = self.generate_traffic_statistics(
            analysis_result.traffic_monitor_result,
            target_ip,
            timestamp
        )
        graphics_files.update(traffic_graphics)

        # Generate security statistics
        security_graphics = self.generate_security_statistics(
            analysis_result.security_status,
            target_ip,
            timestamp
        )
        graphics_files.update(security_graphics)

        return graphics_files


# =====================
# REPORT GENERATOR
# =====================
class ReportGenerator:
    """Generate comprehensive reports with graphics"""

    def __init__(self, output_dir: str = REPORT_DIR):
        self.output_dir = output_dir
        Path(output_dir).mkdir(exist_ok=True)
        self.graphics_gen = GraphicsGenerator()

    def generate_pdf_report(self, analysis_result: IPAnalysisResult,
                             graphics_files: Dict[str, str] = None) -> str:
        """Generate PDF report with graphics"""
        if not REPORTLAB_AVAILABLE:
            logger.warning("ReportLab not available, generating HTML instead")
            return self.generate_html_report(analysis_result, graphics_files)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_filename = os.path.join(
            self.output_dir,
            f"RED_BULLFROG_IP_Analysis_{analysis_result.target_ip}_{timestamp}.pdf"
        )

        doc = SimpleDocTemplate(
            report_filename,
            pagesize=A4,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=72
        )

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#2c3e50'),
            alignment=TA_CENTER,
            spaceAfter=30
        )

        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#34495e'),
            spaceAfter=12,
            spaceBefore=20
        )

        normal_style = styles['Normal']
        normal_style.fontSize = 10

        story = []

        # Title
        story.append(Paragraph("🐸 RED-BULLFROG IP ANALYSIS REPORT", title_style))
        story.append(Paragraph(f"Target: {analysis_result.target_ip}", heading_style))
        story.append(Paragraph(f"Analysis Time: {analysis_result.timestamp[:19]}",
                                normal_style))
        story.append(Spacer(1, 20))

        # Executive Summary
        story.append(Paragraph("EXECUTIVE SUMMARY", heading_style))

        risk_level = analysis_result.security_status.get('risk_level', 'unknown').upper()
        risk_color = ('red' if risk_level in ['CRITICAL', 'HIGH']
                      else 'orange' if risk_level == 'MEDIUM' else 'green')

        summary_text = f"""
        This report presents a comprehensive analysis of IP address <b>{analysis_result.target_ip}</b>.
        The security risk level is <font color="{risk_color}"><b>{risk_level}</b></font> with a risk score of
        <b>{analysis_result.security_status.get('risk_score', 0)}</b>.
        """
        story.append(Paragraph(summary_text, normal_style))
        story.append(Spacer(1, 12))

        # Key Findings
        story.append(Paragraph("KEY FINDINGS", heading_style))

        findings = []
        ping_result = analysis_result.ping_result
        findings.append(f"• Ping Status: {'Online' if ping_result.get('success') else 'Offline'}")

        if ping_result.get('avg_rtt'):
            findings.append(f"• Average Latency: {ping_result.get('avg_rtt')}ms")

        geo = analysis_result.geolocation_result
        findings.append(f"• Location: {geo.get('country', 'Unknown')}, {geo.get('city', 'Unknown')}")
        findings.append(f"• ISP: {geo.get('isp', 'Unknown')}")

        ports = analysis_result.port_scan_result.get('open_ports', [])
        findings.append(f"• Open Ports: {len(ports)}")

        traffic = analysis_result.traffic_monitor_result
        findings.append(f"• Traffic Level: {traffic.get('threat_level', 'low').upper()}")
        findings.append(f"• Active Connections: {traffic.get('connection_count', 0)}")

        for finding in findings:
            story.append(Paragraph(finding, normal_style))

        story.append(Spacer(1, 20))

        # Add graphics if available
        if graphics_files:
            story.append(Paragraph("STATISTICAL VISUALIZATIONS", heading_style))

            for graphic_type, graphic_path in graphics_files.items():
                if os.path.exists(graphic_path):
                    title = graphic_type.replace('_', ' ').title()
                    story.append(Paragraph(title, styles['Heading3']))
                    story.append(Spacer(1, 10))

                    try:
                        img = Image(graphic_path, width=6*inch, height=4.5*inch)
                        story.append(img)
                    except Exception as e:
                        logger.error(f"Error adding image {graphic_path}: {e}")
                    story.append(Spacer(1, 15))

        story.append(PageBreak())

        # Detailed Analysis
        story.append(Paragraph("DETAILED ANALYSIS", heading_style))

        # Ping Results
        story.append(Paragraph("1. Ping Analysis", styles['Heading3']))
        ping_table_data = [
            ['Metric', 'Value'],
            ['Status', 'Online' if ping_result.get('success') else 'Offline'],
            ['Average RTT', f"{ping_result.get('avg_rtt', 'N/A')}ms"],
            ['Packet Loss', f"{ping_result.get('packet_loss', 0)}%"]
        ]

        ping_table = Table(ping_table_data, colWidths=[2*inch, 3*inch])
        ping_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(ping_table)
        story.append(Spacer(1, 15))

        # Port Scan Results
        story.append(Paragraph("2. Port Scan Results", styles['Heading3']))

        if ports:
            port_table_data = [['Port', 'State', 'Service']]
            for port_info in ports[:20]:
                port_table_data.append([
                    str(port_info.get('port', 'N/A')),
                    port_info.get('state', 'unknown'),
                    port_info.get('service', 'unknown')
                ])

            port_table = Table(port_table_data, colWidths=[1.5*inch, 1.5*inch, 2*inch])
            port_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            story.append(port_table)
        else:
            story.append(Paragraph("No open ports detected.", normal_style))

        story.append(Spacer(1, 15))

        # Geolocation
        story.append(Paragraph("3. Geolocation", styles['Heading3']))
        geo_table_data = [
            ['Country', geo.get('country', 'Unknown')],
            ['Region', geo.get('region', 'Unknown')],
            ['City', geo.get('city', 'Unknown')],
            ['ISP', geo.get('isp', 'Unknown')]
        ]

        geo_table = Table(geo_table_data, colWidths=[2*inch, 3*inch])
        geo_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(geo_table)
        story.append(Spacer(1, 15))

        # Traffic Monitoring
        story.append(Paragraph("4. Traffic Monitoring", styles['Heading3']))

        traffic_table_data = [
            ['Threat Level', traffic.get('threat_level', 'unknown').upper()],
            ['Connection Count', str(traffic.get('connection_count', 0))]
        ]

        traffic_table = Table(traffic_table_data, colWidths=[2*inch, 3*inch])
        traffic_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(traffic_table)
        story.append(Spacer(1, 15))

        # Security Assessment
        story.append(Paragraph("5. Security Assessment", styles['Heading3']))

        security = analysis_result.security_status
        security_table_data = [
            ['Risk Level', security.get('risk_level', 'unknown').upper()],
            ['Risk Score', str(security.get('risk_score', 0))],
            ['Blocked Status', 'Blocked' if security.get('is_blocked') else 'Not Blocked']
        ]

        security_table = Table(security_table_data, colWidths=[2*inch, 3*inch])
        security_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(security_table)
        story.append(Spacer(1, 15))

        # Threats Detected
        if security.get('threats_detected'):
            story.append(Paragraph("Threats Detected:", styles['Heading4']))
            for threat in security['threats_detected']:
                story.append(Paragraph(f"• {threat}", normal_style))
            story.append(Spacer(1, 10))

        # Recommendations
        story.append(Paragraph("RECOMMENDATIONS", heading_style))

        if analysis_result.recommendations:
            for rec in analysis_result.recommendations:
                story.append(Paragraph(f"• {rec}", normal_style))
        else:
            story.append(Paragraph("No specific recommendations at this time.", normal_style))

        # Footer
        story.append(Spacer(1, 30))
        story.append(Paragraph(
            f"Report generated by RED-BULLFROG v1.0.0 | "
            f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            styles['Italic']
        ))

        # Build PDF
        doc.build(story)
        return report_filename

    def generate_html_report(self, analysis_result: IPAnalysisResult,
                              graphics_files: Dict[str, str] = None) -> str:
        """Generate HTML report with graphics"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_filename = os.path.join(
            self.output_dir,
            f"RED_BULLFROG_IP_Analysis_{analysis_result.target_ip}_{timestamp}.html"
        )

        risk_level = analysis_result.security_status.get('risk_level', 'unknown')
        risk_color = {
            'critical': '#dc3545',
            'high': '#fd7e14',
            'medium': '#ffc107',
            'low': '#28a745'
        }.get(risk_level, '#6c757d')

        html_content = f"""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>RED-BULLFROG IP Analysis Report - {analysis_result.target_ip}</title>
            <style>
                body {{
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                    line-height: 1.6;
                    color: #333;
                    max-width: 1200px;
                    margin: 0 auto;
                    padding: 20px;
                    background-color: #f8f9fa;
                }}
                .header {{
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    padding: 30px;
                    border-radius: 10px;
                    margin-bottom: 30px;
                    text-align: center;
                }}
                .header h1 {{
                    margin: 0;
                    font-size: 2.5em;
                }}
                .section {{
                    background: white;
                    padding: 25px;
                    border-radius: 10px;
                    margin-bottom: 25px;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
                }}
                .section h2 {{
                    color: #495057;
                    border-bottom: 3px solid #667eea;
                    padding-bottom: 10px;
                    margin-top: 0;
                }}
                .risk-badge {{
                    display: inline-block;
                    padding: 8px 16px;
                    border-radius: 20px;
                    font-weight: bold;
                    color: white;
                    background-color: {risk_color};
                }}
                table {{
                    width: 100%;
                    border-collapse: collapse;
                    margin-top: 20px;
                }}
                th, td {{
                    padding: 12px;
                    text-align: left;
                    border-bottom: 1px solid #dee2e6;
                }}
                th {{
                    background-color: #667eea;
                    color: white;
                }}
                .graphics-container {{
                    display: grid;
                    grid-template-columns: repeat(auto-fit, minmax(500px, 1fr));
                    gap: 20px;
                    margin-top: 20px;
                }}
                .graphic-item {{
                    background: white;
                    padding: 15px;
                    border-radius: 8px;
                    box-shadow: 0 2px 5px rgba(0,0,0,0.1);
                }}
                .graphic-item img {{
                    max-width: 100%;
                    height: auto;
                    border-radius: 5px;
                }}
                .recommendation {{
                    background: #e7f5ff;
                    padding: 15px;
                    border-radius: 8px;
                    margin: 10px 0;
                    border-left: 4px solid #339af0;
                }}
                .footer {{
                    text-align: center;
                    margin-top: 40px;
                    padding: 20px;
                    color: #6c757d;
                }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>🐸 RED-BULLFROG IP Analysis Report</h1>
                <p>Target: {analysis_result.target_ip} | Analysis Time: {analysis_result.timestamp[:19]}</p>
                <div style="margin-top: 20px;">
                    <span class="risk-badge">Risk Level: {risk_level.upper()}</span>
                </div>
            </div>

            <div class="section">
                <h2>Executive Summary</h2>
                <p>This comprehensive analysis of <strong>{analysis_result.target_ip}</strong> reveals a security risk level of
                <strong style="color: {risk_color};">{risk_level.upper()}</strong> with a risk score of
                <strong>{analysis_result.security_status.get('risk_score', 0)}</strong>.</p>

                <table>
                    <tr><th>Ping Status</th><td>{'Online' if analysis_result.ping_result.get('success') else 'Offline'}</td></tr>
                    <tr><th>Open Ports</th><td>{len(analysis_result.port_scan_result.get('open_ports', []))}</td></tr>
                    <tr><th>Traffic Level</th><td>{analysis_result.traffic_monitor_result.get('threat_level', 'low').upper()}</td></tr>
                    <tr><th>Active Connections</th><td>{analysis_result.traffic_monitor_result.get('connection_count', 0)}</td></tr>
                </table>
            </div>
        """

        # Add graphics section
        if graphics_files:
            html_content += """
            <div class="section">
                <h2>Statistical Visualizations</h2>
                <div class="graphics-container">
            """

            for graphic_type, graphic_path in graphics_files.items():
                if os.path.exists(graphic_path):
                    rel_path = os.path.relpath(graphic_path, self.output_dir)
                    title = graphic_type.replace('_', ' ').title()
                    html_content += f"""
                    <div class="graphic-item">
                        <h3>{title}</h3>
                        <img src="{rel_path}" alt="{title}">
                    </div>
                    """

            html_content += """
                </div>
            </div>
            """

        # Detailed analysis
        html_content += f"""
            <div class="section">
                <h2>Detailed Analysis</h2>

                <h3>Geolocation</h3>
                <table>
                    <tr><th>Country</th><td>{analysis_result.geolocation_result.get('country', 'Unknown')}</td></tr>
                    <tr><th>Region</th><td>{analysis_result.geolocation_result.get('region', 'Unknown')}</td></tr>
                    <tr><th>City</th><td>{analysis_result.geolocation_result.get('city', 'Unknown')}</td></tr>
                    <tr><th>ISP</th><td>{analysis_result.geolocation_result.get('isp', 'Unknown')}</td></tr>
                </table>
        """

        # Port scan results
        ports = analysis_result.port_scan_result.get('open_ports', [])
        if ports:
            html_content += """
                <h3>Open Ports</h3>
                <table>
                    <tr><th>Port</th><th>State</th><th>Service</th></tr>
            """
            for port_info in ports[:30]:
                html_content += f"""
                    <tr>
                        <td>{port_info.get('port', 'N/A')}</td>
                        <td>{port_info.get('state', 'unknown')}</td>
                        <td>{port_info.get('service', 'unknown')}</td>
                    </tr>
                """
            html_content += "</table>"

        # Threats
        threats = analysis_result.security_status.get('threats_detected', [])
        if threats:
            html_content += """
                <h3>Threats Detected</h3>
                <ul>
            """
            for threat in threats:
                html_content += f"<li>{threat}</li>"
            html_content += "</ul>"

        # Recommendations
        html_content += """
            </div>

            <div class="section">
                <h2>Recommendations</h2>
        """

        if analysis_result.recommendations:
            for rec in analysis_result.recommendations:
                html_content += f'<div class="recommendation">• {rec}</div>'
        else:
            html_content += '<p>No specific recommendations at this time.</p>'

        html_content += """
            </div>

            <div class="footer">
                <p>Report generated by RED-BULLFROG v1.0.0 | Advanced IP Analysis Tool</p>
            </div>
        </body>
        </html>
        """

        with open(report_filename, 'w', encoding='utf-8') as f:
            f.write(html_content)

        return report_filename

    def generate_report(self, analysis_result: IPAnalysisResult,
                         format: str = "both") -> Dict[str, str]:
        """Generate report in specified format"""
        reports = {}

        # Generate graphics
        graphics_files = {}
        if analysis_result.graphics_files:
            graphics_files = analysis_result.graphics_files
        elif self.graphics_gen:
            graphics_files = self.graphics_gen.generate_comprehensive_statistics(
                analysis_result
            )
            analysis_result.graphics_files = graphics_files

        # Generate PDF report
        if format in ["pdf", "both"]:
            try:
                pdf_report = self.generate_pdf_report(analysis_result, graphics_files)
                reports['pdf'] = pdf_report
            except Exception as e:
                logger.error(f"PDF generation error: {e}")

        # Generate HTML report
        if format in ["html", "both"]:
            try:
                html_report = self.generate_html_report(analysis_result, graphics_files)
                reports['html'] = html_report
            except Exception as e:
                logger.error(f"HTML generation error: {e}")

        return reports


# =====================
# IP ANALYSIS ENGINE
# =====================
class IPAnalysisEngine:
    """Complete IP analysis engine"""

    def __init__(self, config: RedBullfrogConfig, db: DatabaseManager):
        self.config = config
        self.db = db
        self.report_gen = ReportGenerator()

    def execute_command(self, cmd: List[str], timeout: int = 30) -> Tuple[bool, str]:
        """Execute shell command"""
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=timeout,
                encoding='utf-8',
                errors='ignore'
            )
            return result.returncode == 0, result.stdout + result.stderr
        except subprocess.TimeoutExpired:
            return False, f"Command timed out after {timeout} seconds"
        except Exception as e:
            return False, str(e)

    def ping_target(self, target: str, count: int = 4) -> Dict[str, Any]:
        """Ping target IP address"""
        result = {
            "success": False,
            "output": "",
            "avg_rtt": None,
            "packet_loss": 100
        }

        try:
            if platform.system().lower() == 'windows':
                cmd = ['ping', '-n', str(count), target]
            else:
                cmd = ['ping', '-c', str(count), '-W', '2', target]

            success, output = self.execute_command(cmd, timeout=15)
            result["success"] = success
            result["output"] = output[:500]

            # Parse RTT from output
            if success:
                if platform.system().lower() == 'windows':
                    match = re.search(r'Average = (\d+)ms', output)
                    if match:
                        result["avg_rtt"] = int(match.group(1))
                else:
                    match = re.search(r'rtt min/avg/max/mdev = [\d.]+/([\d.]+)/', output)
                    if match:
                        result["avg_rtt"] = float(match.group(1))

                # Parse packet loss
                loss_match = re.search(r'(\d+)% packet loss', output)
                if loss_match:
                    result["packet_loss"] = int(loss_match.group(1))
                else:
                    result["packet_loss"] = 0
        except Exception as e:
            result["output"] = f"Error: {str(e)}"

        return result

    def scan_ports(self, target: str) -> Dict[str, Any]:
        """Scan common ports on target IP"""
        result = {
            "success": False,
            "output": "",
            "open_ports": [],
            "scan_type": "common_ports"
        }

        common_ports = [
            21, 22, 23, 25, 53, 80, 110, 111, 135, 139, 143, 443,
            445, 993, 995, 1723, 3306, 3389, 5900, 8080, 8443
        ]

        try:
            result["success"] = True
            result["output"] = "Using socket scanner"

            for port in common_ports:
                try:
                    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    sock.settimeout(1)
                    sock_result = sock.connect_ex((target, port))
                    if sock_result == 0:
                        try:
                            service = socket.getservbyport(port)
                        except Exception:
                            service = "unknown"

                        result["open_ports"].append({
                            "port": port,
                            "protocol": "tcp",
                            "service": service,
                            "state": "open"
                        })
                    sock.close()
                except Exception:
                    pass

            result["output"] = f"Found {len(result['open_ports'])} open ports"

        except Exception as e:
            result["output"] = f"Error: {str(e)}"

        return result

    def get_geolocation(self, target: str) -> Dict[str, Any]:
        """Get IP geolocation"""
        result = {
            "success": False,
            "country": "Unknown",
            "region": "Unknown",
            "city": "Unknown",
            "isp": "Unknown",
            "lat": "Unknown",
            "lon": "Unknown",
            "org": "Unknown"
        }

        try:
            response = requests.get(
                f"http://ip-api.com/json/{target}",
                timeout=10
            )
            if response.status_code == 200:
                data = response.json()
                if data.get('status') == 'success':
                    result["success"] = True
                    result["country"] = data.get('country', 'Unknown')
                    result["region"] = data.get('regionName', 'Unknown')
                    result["city"] = data.get('city', 'Unknown')
                    result["isp"] = data.get('isp', 'Unknown')
                    result["lat"] = data.get('lat', 'Unknown')
                    result["lon"] = data.get('lon', 'Unknown')
                    result["org"] = data.get('org', 'Unknown')
        except Exception as e:
            logger.error(f"Geolocation error: {e}")

        return result

    def monitor_traffic(self, target: str) -> Dict[str, Any]:
        """Monitor traffic to/from target IP"""
        result = {
            "success": False,
            "output": "",
            "connections": [],
            "connection_count": 0,
            "threat_level": "low"
        }

        try:
            duration = min(self.config.monitoring_duration, 10)
            result["output"] = f"Monitoring traffic for {duration}s..."

            # Use psutil if available for real monitoring
            if PSUTIL_AVAILABLE:
                connections_seen = {}

                for _ in range(duration):
                    try:
                        for conn in psutil.net_connections(kind='inet'):
                            if conn.raddr and conn.raddr.ip == target:
                                conn_key = f"{conn.laddr.ip}:{conn.laddr.port}-{conn.raddr.ip}:{conn.raddr.port}"
                                if conn_key not in connections_seen:
                                    connections_seen[conn_key] = {
                                        "protocol": "TCP" if conn.type == socket.SOCK_STREAM else "UDP",
                                        "state": conn.status,
                                        "local": f"{conn.laddr.ip}:{conn.laddr.port}",
                                        "remote": f"{conn.raddr.ip}:{conn.raddr.port}",
                                        "timestamp": datetime.now().isoformat()
                                    }
                    except Exception:
                        pass
                    time.sleep(1)

                result["connections"] = list(connections_seen.values())
                result["connection_count"] = len(connections_seen)
            else:
                # Fallback: check if we can establish connections
                result["connections"] = []
                result["connection_count"] = 0

            result["success"] = True

            # Determine threat level
            if result["connection_count"] > 5:
                result["threat_level"] = "high"
            elif result["connection_count"] > 2:
                result["threat_level"] = "medium"
            else:
                result["threat_level"] = "low"

        except Exception as e:
            result["output"] = f"Error: {str(e)}"

        return result

    def analyze_security(self, target: str, port_scan: Dict,
                          traffic_monitor: Dict) -> Dict[str, Any]:
        """Analyze security status of target IP"""
        result = {
            "is_blocked": self.db.is_ip_blocked(target),
            "risk_score": 0,
            "risk_level": "low",
            "threats_detected": [],
            "open_ports": [p.get('port') for p in port_scan.get('open_ports', [])],
            "traffic_level": traffic_monitor.get('threat_level', 'low')
        }

        risk_score = 0

        # Check open ports
        open_ports_count = len(port_scan.get("open_ports", []))
        if open_ports_count > 10:
            risk_score += 30
            result["threats_detected"].append("Multiple open ports detected")
        elif open_ports_count > 5:
            risk_score += 15
            result["threats_detected"].append("Several open ports detected")
        elif open_ports_count > 0:
            risk_score += 5

        # Check for sensitive ports
        sensitive_ports = [21, 22, 23, 3389, 5900]
        for port_info in port_scan.get("open_ports", []):
            try:
                port = int(port_info.get("port", 0))
                if port in sensitive_ports:
                    risk_score += 10
                    result["threats_detected"].append(f"Sensitive port {port} open")
            except Exception:
                pass

        # Check traffic
        traffic_connections = traffic_monitor.get("connection_count", 0)
        if traffic_connections > 10:
            risk_score += 25
            result["threats_detected"].append("High traffic volume detected")
        elif traffic_connections > 5:
            risk_score += 10
            result["threats_detected"].append("Moderate traffic volume detected")

        # Check if previously blocked
        if result["is_blocked"]:
            risk_score += 50
            result["threats_detected"].append("Previously blocked IP address")

        # Determine risk level
        result["risk_score"] = risk_score
        if risk_score >= 70:
            result["risk_level"] = "critical"
        elif risk_score >= 40:
            result["risk_level"] = "high"
        elif risk_score >= 20:
            result["risk_level"] = "medium"
        else:
            result["risk_level"] = "low"

        return result

    def generate_recommendations(self, analysis: Dict) -> List[str]:
        """Generate security recommendations based on analysis"""
        recommendations = []

        ping_result = analysis.get("ping_result", {})
        if not ping_result.get("success", False):
            recommendations.append(
                "Target is not responding to ping - may be down or blocking ICMP"
            )
        elif ping_result.get("packet_loss", 100) > 20:
            recommendations.append(
                f"High packet loss ({ping_result.get('packet_loss', 0)}%) - "
                f"network instability detected"
            )

        port_scan = analysis.get("port_scan_result", {})
        open_ports = port_scan.get("open_ports", [])
        if len(open_ports) > 10:
            recommendations.append(
                "Multiple open ports detected - consider closing unnecessary ports"
            )

        for port_info in open_ports:
            port = port_info.get("port", "")
            if port in [23, 3389]:
                recommendations.append(
                    f"Port {port} (telnet/RDP) is open - consider using SSH/VPN instead"
                )
            elif port in [21]:
                recommendations.append(
                    f"Port {port} (FTP) is open - consider using SFTP/FTPS"
                )

        traffic = analysis.get("traffic_monitor_result", {})
        if traffic.get("threat_level") == "high":
            recommendations.append(
                "High traffic volume detected - possible scanning or attack"
            )

        if analysis.get("security_status", {}).get("risk_level") in ["critical", "high"]:
            recommendations.append(
                "Consider blocking this IP address due to high risk"
            )

        if not recommendations:
            recommendations.append("No immediate security concerns detected")

        return recommendations

    def analyze_ip(self, target: str, generate_report: bool = True,
                   report_format: str = "both",
                   platform: str = "cli") -> Tuple[IPAnalysisResult, Dict[str, str]]:
        """Complete IP analysis with report generation"""
        reports = {}

        try:
            # Validate IP address
            try:
                ipaddress.ip_address(target)
            except ValueError:
                try:
                    target = socket.gethostbyname(target)
                except Exception:
                    result = IPAnalysisResult(
                        target_ip=target,
                        timestamp=datetime.now().isoformat(),
                        ping_result={"success": False, "output": "Invalid IP or hostname"},
                        traceroute_result={"success": False, "output": "Invalid IP or hostname"},
                        port_scan_result={"success": False, "output": "Invalid IP or hostname"},
                        geolocation_result={"success": False},
                        traffic_monitor_result={"success": False, "output": "Invalid IP or hostname"},
                        security_status={},
                        recommendations=["Invalid IP address or hostname"],
                        success=False,
                        error="Invalid IP or hostname"
                    )
                    return result, reports

            logger.info(f"Starting analysis for IP: {target}")

            # Perform all checks
            ping_result = self.ping_target(target)
            port_scan_result = self.scan_ports(target)
            geolocation_result = self.get_geolocation(target)
            traffic_monitor_result = self.monitor_traffic(target)
            security_status = self.analyze_security(
                target, port_scan_result, traffic_monitor_result
            )

            # Create traceroute result (simplified)
            traceroute_result = {
                "success": False,
                "output": "Traceroute disabled for speed",
                "hops": []
            }

            # Generate recommendations
            analysis_dict = {
                "ping_result": ping_result,
                "port_scan_result": port_scan_result,
                "traffic_monitor_result": traffic_monitor_result,
                "geolocation_result": geolocation_result,
                "security_status": security_status
            }
            recommendations = self.generate_recommendations(analysis_dict)

            # Create result object
            result = IPAnalysisResult(
                target_ip=target,
                timestamp=datetime.now().isoformat(),
                ping_result=ping_result,
                traceroute_result=traceroute_result,
                port_scan_result=port_scan_result,
                geolocation_result=geolocation_result,
                traffic_monitor_result=traffic_monitor_result,
                security_status=security_status,
                recommendations=recommendations,
                success=True
            )

            # Generate report if requested
            if generate_report:
                reports = self.report_gen.generate_report(result, report_format)

                report_path = reports.get('pdf', reports.get('html', ''))
                graphics_path = GRAPHICS_DIR
                self.db.save_analysis(
                    target, result.to_dict(), report_path, graphics_path,
                    source="local", platform=platform
                )
            else:
                self.db.save_analysis(
                    target, result.to_dict(), source="local", platform=platform
                )

            logger.info(f"Analysis completed for IP: {target}")
            return result, reports

        except Exception as e:
            logger.error(f"Analysis failed for {target}: {e}")
            result = IPAnalysisResult(
                target_ip=target,
                timestamp=datetime.now().isoformat(),
                ping_result={"success": False, "output": str(e)},
                traceroute_result={"success": False, "output": str(e)},
                port_scan_result={"success": False, "output": str(e)},
                geolocation_result={"success": False},
                traffic_monitor_result={"success": False, "output": str(e)},
                security_status={},
                recommendations=["Analysis failed due to error"],
                success=False,
                error=str(e)
            )
            return result, reports

    def generate_security_statistics(self, target_ip: str) -> Dict[str, str]:
        """Generate security statistics graphics for a target IP"""
        graphics_files = {}

        try:
            analyses = self.db.get_analysis_by_ip(target_ip)
            if not analyses:
                logger.warning(f"No analysis found for IP: {target_ip}")
                return graphics_files

            latest = analyses[0]
            analysis_data = json.loads(latest['analysis_result'])
            result = IPAnalysisResult(**analysis_data)

            graphics_files = self.report_gen.graphics_gen.generate_comprehensive_statistics(
                result
            )

            logger.info(f"Generated statistics graphics for IP: {target_ip}")

        except Exception as e:
            logger.error(f"Failed to generate statistics for {target_ip}: {e}")

        return graphics_files


# =====================
# PLATFORM INTERFACE BASE
# =====================
class PlatformInterface(ABC):
    """Abstract base class for platform interfaces"""

    def __init__(self, name: str, config: PlatformConfig,
                  engine: IPAnalysisEngine, db: DatabaseManager):
        self.name = name
        self.config = config
        self.engine = engine
        self.db = db
        self.running = False

    @abstractmethod
    def start(self) -> bool:
        """Start the platform interface"""
        pass

    @abstractmethod
    def stop(self) -> bool:
        """Stop the platform interface"""
        pass

    @abstractmethod
    def send_message(self, message: str, channel_id: str = None) -> bool:
        """Send a message to the platform"""
        pass

    @abstractmethod
    def send_file(self, file_path: str, channel_id: str = None) -> bool:
        """Send a file to the platform"""
        pass


# =====================
# DISCORD BOT
# =====================
class DiscordBot(PlatformInterface):
    """Discord bot interface"""

    def __init__(self, config: PlatformConfig, engine: IPAnalysisEngine,
                  db: DatabaseManager, keep_awake: KeepAwakeManager,
                  traffic_monitor: TrafficMonitor):
        super().__init__("discord", config, engine, db)
        self.keep_awake = keep_awake
        self.traffic_monitor = traffic_monitor
        self.bot = None

    def start(self) -> bool:
        """Start Discord bot"""
        if not DISCORD_AVAILABLE:
            logger.error("Discord.py not installed")
            return False

        if not self.config.token:
            logger.error("Discord token not configured")
            return False

        try:
            intents = discord.Intents.default()
            intents.message_content = True

            self.bot = commands.Bot(
                command_prefix='!',
                intents=intents,
                help_command=None
            )

            @self.bot.event
            async def on_ready():
                logger.info(f'Discord bot connected as {self.bot.user}')
                await self.bot.change_presence(
                    activity=discord.Activity(
                        type=discord.ActivityType.watching,
                        name="!help | RED-BULLFROG"
                    )
                )

            @self.bot.command(name='help')
            async def help_command(ctx):
                """Show help"""
                embed = discord.Embed(
                    title="🐸 RED-BULLFROG v1.0.0 - Commands",
                    description="Advanced Cybersecurity Tool",
                    color=discord.Color.blue()
                )

                embed.add_field(
                    name="📊 ANALYSIS",
                    value=(
                        "`!analyze <ip>` - Complete IP analysis\n"
                        "`!stats <ip>` - Generate statistics graphics\n"
                        "`!quick <ip>` - Quick port scan\n"
                        "`!ping <ip>` - Ping target\n"
                        "`!geo <ip>` - Geolocation lookup"
                    ),
                    inline=False
                )

                embed.add_field(
                    name="🖥️ KEEP-AWAKE",
                    value=(
                        "`!keepawake start` - Start keep-awake\n"
                        "`!keepawake stop` - Stop keep-awake\n"
                        "`!keepawake status` - Check status"
                    ),
                    inline=False
                )

                embed.add_field(
                    name="🌐 TRAFFIC",
                    value=(
                        "`!traffic` - Live traffic snapshot\n"
                        "`!traffic analysis` - Full traffic analysis\n"
                        "`!traffic monitor start` - Start monitoring"
                    ),
                    inline=False
                )

                embed.add_field(
                    name="🛡️ SECURITY",
                    value=(
                        "`!block <ip> [reason]` - Block an IP\n"
                        "`!unblock <ip>` - Unblock an IP\n"
                        "`!blocked` - List blocked IPs\n"
                        "`!monitor <ip>` - Add IP to monitoring"
                    ),
                    inline=False
                )

                embed.add_field(
                    name="📈 STATUS",
                    value=(
                        "`!status` - System status\n"
                        "`!alerts` - View alerts\n"
                        "`!list` - Recent analyses"
                    ),
                    inline=False
                )

                await ctx.send(embed=embed)

            @self.bot.command(name='analyze')
            async def analyze_command(ctx, target: str):
                """Complete IP analysis with report generation"""
                start_time = time.time()
                await ctx.send(f"🔍 Analyzing `{target}`... This may take a minute.")

                result, reports = self.engine.analyze_ip(
                    target, generate_report=True,
                    report_format="both", platform="discord"
                )

                execution_time = int((time.time() - start_time) * 1000)
                self.db.log_command(
                    str(ctx.author.id), ctx.author.name, "discord",
                    "analyze", target, result.success, execution_time
                )

                if result.success:
                    embed = discord.Embed(
                        title=f"📊 IP Analysis: {result.target_ip}",
                        color=(discord.Color.red()
                               if result.security_status.get('risk_level') in ['critical', 'high']
                               else discord.Color.green()),
                        timestamp=datetime.now()
                    )

                    ping = result.ping_result
                    ping_text = f"{'✅ Online' if ping.get('success') else '❌ Offline'}"
                    if ping.get('avg_rtt'):
                        ping_text += f"\nAvg: {ping.get('avg_rtt')}ms"
                    embed.add_field(name="Ping", value=ping_text, inline=True)

                    geo = result.geolocation_result
                    geo_text = f"{geo.get('country', 'Unknown')}\n{geo.get('city', 'Unknown')}"
                    embed.add_field(name="Location", value=geo_text, inline=True)

                    ports = result.port_scan_result.get('open_ports', [])
                    port_text = f"Open ports: {len(ports)}"
                    if ports:
                        top_ports = [str(p.get('port', '')) for p in ports[:3]]
                        port_text += f"\nPorts: {', '.join(top_ports)}"
                    embed.add_field(name="Port Scan", value=port_text, inline=True)

                    security = result.security_status
                    risk_text = (
                        f"Risk: {security.get('risk_level', 'unknown').upper()}\n"
                        f"Score: {security.get('risk_score', 0)}"
                    )
                    embed.add_field(name="Security", value=risk_text, inline=True)

                    await ctx.send(embed=embed)

                    if reports:
                        await ctx.send("**📄 Generated Reports:**")
                        if 'pdf' in reports and os.path.exists(reports['pdf']):
                            await ctx.send(file=File(reports['pdf']))
                        if 'html' in reports and os.path.exists(reports['html']):
                            await ctx.send(file=File(reports['html']))
                else:
                    await ctx.send(f"❌ Analysis failed: {result.error}")

            @self.bot.command(name='stats')
            async def stats_command(ctx, target: str):
                """Generate security statistics graphics"""
                await ctx.send(f"📈 Generating statistics for `{target}`...")

                graphics_files = self.engine.generate_security_statistics(target)

                self.db.log_command(
                    str(ctx.author.id), ctx.author.name, "discord",
                    "stats", target, bool(graphics_files)
                )

                if graphics_files:
                    embed = discord.Embed(
                        title=f"📊 Statistics: {target}",
                        description="Generated statistics graphics",
                        color=discord.Color.blue()
                    )
                    await ctx.send(embed=embed)

                    for graphic_path in graphics_files.values():
                        if os.path.exists(graphic_path):
                            await ctx.send(file=File(graphic_path))
                else:
                    await ctx.send(
                        f"No statistics found for IP: {target}\n"
                        f"Try running `!analyze {target}` first."
                    )

            @self.bot.command(name='keepawake')
            async def keepawake_command(ctx, action: str = "status"):
                """Control keep-awake"""
                if action == "start":
                    self.keep_awake.start()
                    embed = discord.Embed(
                        title="🖥️ Keep-Awake Started",
                        description=f"Mode: {self.keep_awake.status.mode}",
                        color=discord.Color.green()
                    )
                    await ctx.send(embed=embed)
                elif action == "stop":
                    self.keep_awake.stop()
                    embed = discord.Embed(
                        title="🖥️ Keep-Awake Stopped",
                        description="System sleep enabled",
                        color=discord.Color.orange()
                    )
                    await ctx.send(embed=embed)
                else:
                    status = self.keep_awake.get_status()
                    embed = discord.Embed(
                        title="🖥️ Keep-Awake Status",
                        color=(discord.Color.green() if status['enabled']
                               else discord.Color.red())
                    )
                    embed.add_field(
                        name="Status",
                        value="✅ Active" if status['enabled'] else "❌ Inactive",
                        inline=True
                    )
                    embed.add_field(
                        name="Mode",
                        value=status['mode'],
                        inline=True
                    )
                    embed.add_field(
                        name="Duration",
                        value=f"{status['duration_seconds']}s",
                        inline=True
                    )
                    await ctx.send(embed=embed)

            @self.bot.command(name='traffic')
            async def traffic_command(ctx, action: str = "snapshot"):
                """Traffic monitoring commands"""
                if action == "analysis":
                    analysis = self.traffic_monitor.analyze_traffic()
                    embed = discord.Embed(
                        title="🌐 Traffic Analysis",
                        color=(discord.Color.red()
                               if analysis.severity in ['critical', 'suspicious']
                               else discord.Color.green())
                    )
                    embed.add_field(
                        name="Total Connections",
                        value=str(analysis.total_connections),
                        inline=True
                    )
                    embed.add_field(
                        name="Active",
                        value=str(analysis.active_connections),
                        inline=True
                    )
                    embed.add_field(
                        name="Severity",
                        value=analysis.severity.upper(),
                        inline=True
                    )
                    embed.add_field(
                        name="Suspicious",
                        value=str(len(analysis.suspicious_connections)),
                        inline=True
                    )
                    await ctx.send(embed=embed)
                elif action == "monitor":
                    if self.traffic_monitor.running:
                        self.traffic_monitor.stop()
                        await ctx.send("🛑 Traffic monitoring stopped")
                    else:
                        self.traffic_monitor.start()
                        await ctx.send("▶️ Traffic monitoring started")
                else:
                    connections = self.traffic_monitor.get_live_connections(10)
                    embed = discord.Embed(
                        title="🌐 Live Traffic Snapshot",
                        description=f"{len(connections)} connections shown",
                        color=discord.Color.blue()
                    )
                    for conn in connections[:5]:
                        embed.add_field(
                            name=f"{conn['protocol']} {conn['status']}",
                            value=f"`{conn['local_address']}:{conn['local_port']}`\n"
                                  f"→ `{conn['remote_address']}:{conn['remote_port']}`",
                            inline=False
                        )
                    await ctx.send(embed=embed)

            @self.bot.command(name='block')
            @commands.has_permissions(administrator=True)
            async def block_command(ctx, ip: str, *, reason: str = "High risk detected"):
                """Block an IP address"""
                try:
                    ipaddress.ip_address(ip)
                except ValueError:
                    await ctx.send(f"❌ Invalid IP address: {ip}")
                    return

                success = self.db.block_ip(ip, reason, f"discord:{ctx.author}")

                if success:
                    embed = discord.Embed(
                        title="🛡️ IP Blocked",
                        description=f"**IP:** `{ip}`\n**Reason:** {reason}\n"
                                    f"**Blocked by:** {ctx.author.mention}",
                        color=discord.Color.red()
                    )
                    await ctx.send(embed=embed)
                else:
                    await ctx.send(f"❌ Failed to block {ip}")

            @self.bot.command(name='unblock')
            @commands.has_permissions(administrator=True)
            async def unblock_command(ctx, ip: str):
                """Unblock an IP address"""
                success = self.db.unblock_ip(ip)

                if success:
                    embed = discord.Embed(
                        title="🔓 IP Unblocked",
                        description=f"**IP:** `{ip}`\n"
                                    f"**Unblocked by:** {ctx.author.mention}",
                        color=discord.Color.green()
                    )
                    await ctx.send(embed=embed)
                else:
                    await ctx.send(f"❌ Failed to unblock {ip}")

            @self.bot.command(name='blocked')
            async def blocked_command(ctx):
                """List blocked IPs"""
                blocked = self.db.get_blocked_ips(active_only=True)

                if not blocked:
                    await ctx.send("✅ No IPs are currently blocked.")
                    return

                embed = discord.Embed(
                    title=f"🛡️ Blocked IPs ({len(blocked)})",
                    color=discord.Color.red()
                )

                for ip_data in blocked[:10]:
                    embed.add_field(
                        name=f"`{ip_data['ip_address']}`",
                        value=f"Reason: {ip_data.get('reason', 'N/A')[:50]}",
                        inline=False
                    )

                await ctx.send(embed=embed)

            @self.bot.command(name='status')
            async def status_command(ctx):
                """Show system status"""
                stats = self.db.get_statistics()
                keep_awake = self.keep_awake.get_status()

                embed = discord.Embed(
                    title="🐸 RED-BULLFROG Status",
                    color=discord.Color.blue()
                )
                embed.add_field(
                    name="📊 Analyses",
                    value=str(stats.get('total_analyses', 0)),
                    inline=True
                )
                embed.add_field(
                    name="🛡️ Blocked IPs",
                    value=str(stats.get('blocked_ips', 0)),
                    inline=True
                )
                embed.add_field(
                    name="⚠️ Alerts",
                    value=str(stats.get('pending_alerts', 0)),
                    inline=True
                )
                embed.add_field(
                    name="🖥️ Keep-Awake",
                    value="✅ Active" if keep_awake['enabled'] else "❌ Inactive",
                    inline=True
                )
                embed.add_field(
                    name="🌐 Traffic Monitor",
                    value="✅ Running" if self.traffic_monitor.running else "❌ Stopped",
                    inline=True
                )
                embed.add_field(
                    name="📡 Monitored IPs",
                    value=str(stats.get('monitored_ips', 0)),
                    inline=True
                )

                await ctx.send(embed=embed)

            @self.bot.command(name='ping')
            async def ping_command(ctx, target: str):
                """Quick ping"""
                result = self.engine.ping_target(target)
                embed = discord.Embed(
                    title=f"🏓 Ping: {target}",
                    color=(discord.Color.green() if result.get('success')
                           else discord.Color.red())
                )
                embed.add_field(
                    name="Status",
                    value="✅ Online" if result.get('success') else "❌ Offline",
                    inline=True
                )
                if result.get('avg_rtt'):
                    embed.add_field(
                        name="Avg RTT",
                        value=f"{result.get('avg_rtt')}ms",
                        inline=True
                    )
                embed.add_field(
                    name="Packet Loss",
                    value=f"{result.get('packet_loss', 0)}%",
                    inline=True
                )
                await ctx.send(embed=embed)

            @self.bot.command(name='geo')
            async def geo_command(ctx, target: str):
                """Geolocation lookup"""
                geo = self.engine.get_geolocation(target)
                if geo.get('success'):
                    embed = discord.Embed(
                        title=f"🌍 Geolocation: {target}",
                        color=discord.Color.blue()
                    )
                    embed.add_field(name="Country", value=geo.get('country', 'Unknown'), inline=True)
                    embed.add_field(name="Region", value=geo.get('region', 'Unknown'), inline=True)
                    embed.add_field(name="City", value=geo.get('city', 'Unknown'), inline=True)
                    embed.add_field(name="ISP", value=geo.get('isp', 'Unknown'), inline=False)
                    embed.add_field(
                        name="Coordinates",
                        value=f"{geo.get('lat', 'Unknown')}, {geo.get('lon', 'Unknown')}",
                        inline=True
                    )
                    await ctx.send(embed=embed)
                else:
                    await ctx.send(f"❌ Geolocation failed for {target}")

            @self.bot.command(name='alerts')
            async def alerts_command(ctx):
                """View unacknowledged alerts"""
                alerts = self.db.get_unacknowledged_alerts(10)

                if not alerts:
                    await ctx.send("✅ No unacknowledged alerts.")
                    return

                embed = discord.Embed(
                    title=f"⚠️ Unacknowledged Alerts ({len(alerts)})",
                    color=discord.Color.orange()
                )

                for alert in alerts[:5]:
                    embed.add_field(
                        name=f"{alert['severity'].upper()} - {alert['alert_type']}",
                        value=alert['message'][:100],
                        inline=False
                    )

                await ctx.send(embed=embed)

            @self.bot.command(name='list')
            async def list_command(ctx):
                """List recent analyses"""
                analyses = self.db.get_recent_analyses(10)

                if not analyses:
                    await ctx.send("No analyses available")
                    return

                embed = discord.Embed(
                    title="📋 Recent Analyses",
                    color=discord.Color.blue()
                )

                for analysis in analyses:
                    embed.add_field(
                        name=analysis['target_ip'],
                        value=(
                            f"{analysis['timestamp'][:16]}\n"
                            f"Report: {'✅' if analysis.get('report_path') else '❌'}"
                        ),
                        inline=True
                    )

                await ctx.send(embed=embed)

            @self.bot.command(name='quick')
            async def quick_command(ctx, target: str):
                """Quick port scan"""
                await ctx.send(f"⚡ Quick scanning `{target}`...")

                port_scan = self.engine.scan_ports(target)

                if port_scan.get('success'):
                    open_ports = port_scan.get('open_ports', [])

                    embed = discord.Embed(
                        title=f"⚡ Quick Scan: {target}",
                        color=discord.Color.blue()
                    )

                    embed.add_field(
                        name="Open Ports",
                        value=str(len(open_ports)),
                        inline=True
                    )

                    if open_ports:
                        port_list = [f"`{p.get('port')}`" for p in open_ports[:10]]
                        embed.add_field(
                            name="Ports",
                            value=", ".join(port_list),
                            inline=False
                        )

                    await ctx.send(embed=embed)
                else:
                    await ctx.send(f"❌ Scan failed")

            self.running = True
            # Start bot in a new event loop
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)

            def run_bot():
                try:
                    loop.run_until_complete(self.bot.start(self.config.token))
                except Exception as e:
                    logger.error(f"Discord bot error: {e}")

            thread = threading.Thread(target=run_bot, daemon=True)
            thread.start()

            logger.info("Discord bot started")
            return True

        except Exception as e:
            logger.error(f"Discord bot start error: {e}")
            return False

    def stop(self) -> bool:
        """Stop Discord bot"""
        if self.bot:
            try:
                asyncio.run_coroutine_threadsafe(
                    self.bot.close(),
                    self.bot.loop
                )
            except Exception:
                pass
        self.running = False
        return True

    def send_message(self, message: str, channel_id: str = None) -> bool:
        """Send message to Discord channel"""
        if not self.bot or not channel_id:
            return False

        try:
            channel = self.bot.get_channel(int(channel_id))
            if channel:
                asyncio.run_coroutine_threadsafe(
                    channel.send(message),
                    self.bot.loop
                )
                return True
        except Exception as e:
            logger.error(f"Discord send message error: {e}")

        return False

    def send_file(self, file_path: str, channel_id: str = None) -> bool:
        """Send file to Discord channel"""
        if not self.bot or not channel_id:
            return False

        try:
            channel = self.bot.get_channel(int(channel_id))
            if channel and os.path.exists(file_path):
                asyncio.run_coroutine_threadsafe(
                    channel.send(file=File(file_path)),
                    self.bot.loop
                )
                return True
        except Exception as e:
            logger.error(f"Discord send file error: {e}")

        return False


# =====================
# TELEGRAM BOT
# =====================
class TelegramBot(PlatformInterface):
    """Telegram bot interface"""

    def __init__(self, config: PlatformConfig, engine: IPAnalysisEngine,
                  db: DatabaseManager, keep_awake: KeepAwakeManager,
                  traffic_monitor: TrafficMonitor):
        super().__init__("telegram", config, engine, db)
        self.keep_awake = keep_awake
        self.traffic_monitor = traffic_monitor
        self.application = None

    def start(self) -> bool:
        """Start Telegram bot"""
        if not TELEGRAM_AVAILABLE:
            logger.error("python-telegram-bot not installed")
            return False

        if not self.config.token:
            logger.error("Telegram token not configured")
            return False

        try:
            self.application = (
                Application.builder()
                .token(self.config.token)
                .build()
            )

            async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
                await update.message.reply_text(
                    "🐸 RED-BULLFROG v1.0.0\n"
                    "Type /help for available commands"
                )

            async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
                help_text = (
                    "🐸 RED-BULLFROG Commands\n\n"
                    "📊 ANALYSIS\n"
                    "/analyze <ip> - Complete IP analysis\n"
                    "/stats <ip> - Statistics graphics\n"
                    "/quick <ip> - Quick port scan\n"
                    "/ping <ip> - Ping target\n"
                    "/geo <ip> - Geolocation\n\n"
                    "🖥️ KEEP-AWAKE\n"
                    "/keepawake start|stop|status\n\n"
                    "🌐 TRAFFIC\n"
                    "/traffic - Live snapshot\n"
                    "/traffic_analysis - Full analysis\n\n"
                    "🛡️ SECURITY\n"
                    "/block <ip> [reason]\n"
                    "/unblock <ip>\n"
                    "/blocked - List blocked IPs\n\n"
                    "📈 STATUS\n"
                    "/status - System status\n"
                    "/alerts - View alerts\n"
                    "/list - Recent analyses"
                )
                await update.message.reply_text(help_text)

            async def analyze_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
                if not context.args:
                    await update.message.reply_text("Usage: /analyze <ip>")
                    return

                target = context.args[0]
                await update.message.reply_text(f"🔍 Analyzing {target}...")

                start_time = time.time()
                result, reports = self.engine.analyze_ip(
                    target, generate_report=True,
                    report_format="both", platform="telegram"
                )

                execution_time = int((time.time() - start_time) * 1000)
                self.db.log_command(
                    str(update.effective_user.id),
                    update.effective_user.username or "unknown",
                    "telegram", "analyze", target,
                    result.success, execution_time
                )

                if result.success:
                    message = (
                        f"📊 IP Analysis: {result.target_ip}\n\n"
                        f"Ping: {'✅ Online' if result.ping_result.get('success') else '❌ Offline'}\n"
                        f"Location: {result.geolocation_result.get('country', 'Unknown')}\n"
                        f"Open Ports: {len(result.port_scan_result.get('open_ports', []))}\n"
                        f"Risk Level: {result.security_status.get('risk_level', 'unknown').upper()}\n"
                        f"Risk Score: {result.security_status.get('risk_score', 0)}"
                    )
                    await update.message.reply_text(message)

                    for format_type, report_path in reports.items():
                        if os.path.exists(report_path):
                            with open(report_path, 'rb') as f:
                                await update.message.reply_document(f)
                else:
                    await update.message.reply_text(f"❌ Analysis failed: {result.error}")

            async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
                if not context.args:
                    await update.message.reply_text("Usage: /stats <ip>")
                    return

                target = context.args[0]
                await update.message.reply_text(f"📈 Generating statistics for {target}...")

                graphics_files = self.engine.generate_security_statistics(target)

                if graphics_files:
                    for graphic_path in graphics_files.values():
                        if os.path.exists(graphic_path):
                            with open(graphic_path, 'rb') as f:
                                await update.message.reply_photo(f)
                else:
                    await update.message.reply_text(f"No statistics found for {target}")

            async def keepawake_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
                action = context.args[0] if context.args else "status"

                if action == "start":
                    self.keep_awake.start()
                    await update.message.reply_text("🖥️ Keep-awake started")
                elif action == "stop":
                    self.keep_awake.stop()
                    await update.message.reply_text("🖥️ Keep-awake stopped")
                else:
                    status = self.keep_awake.get_status()
                    await update.message.reply_text(
                        f"🖥️ Keep-Awake Status\n"
                        f"Status: {'✅ Active' if status['enabled'] else '❌ Inactive'}\n"
                        f"Mode: {status['mode']}\n"
                        f"Duration: {status['duration_seconds']}s"
                    )

            async def traffic_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
                analysis = self.traffic_monitor.analyze_traffic()
                message = (
                    f"🌐 Traffic Analysis\n\n"
                    f"Total Connections: {analysis.total_connections}\n"
                    f"Active: {analysis.active_connections}\n"
                    f"Severity: {analysis.severity.upper()}\n"
                    f"Suspicious: {len(analysis.suspicious_connections)}"
                )
                await update.message.reply_text(message)

            async def block_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
                if not context.args:
                    await update.message.reply_text("Usage: /block <ip> [reason]")
                    return

                ip = context.args[0]
                reason = ' '.join(context.args[1:]) if len(context.args) > 1 else "Manual block"

                try:
                    ipaddress.ip_address(ip)
                except ValueError:
                    await update.message.reply_text(f"❌ Invalid IP: {ip}")
                    return

                success = self.db.block_ip(ip, reason, f"telegram:{update.effective_user.username}")
                if success:
                    await update.message.reply_text(f"🛡️ IP {ip} blocked\nReason: {reason}")
                else:
                    await update.message.reply_text(f"❌ Failed to block {ip}")

            async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
                stats = self.db.get_statistics()
                keep_awake = self.keep_awake.get_status()

                message = (
                    f"🐸 RED-BULLFROG Status\n\n"
                    f"Analyses: {stats.get('total_analyses', 0)}\n"
                    f"Blocked IPs: {stats.get('blocked_ips', 0)}\n"
                    f"Alerts: {stats.get('pending_alerts', 0)}\n"
                    f"Keep-Awake: {'✅ Active' if keep_awake['enabled'] else '❌ Inactive'}\n"
                    f"Traffic Monitor: {'✅ Running' if self.traffic_monitor.running else '❌ Stopped'}"
                )
                await update.message.reply_text(message)

            async def ping_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
                if not context.args:
                    await update.message.reply_text("Usage: /ping <ip>")
                    return

                target = context.args[0]
                result = self.engine.ping_target(target)

                message = (
                    f"🏓 Ping: {target}\n"
                    f"Status: {'✅ Online' if result.get('success') else '❌ Offline'}\n"
                )
                if result.get('avg_rtt'):
                    message += f"Avg RTT: {result.get('avg_rtt')}ms\n"
                message += f"Packet Loss: {result.get('packet_loss', 0)}%"

                await update.message.reply_text(message)

            # Add handlers
            self.application.add_handler(CommandHandler("start", start_command))
            self.application.add_handler(CommandHandler("help", help_command))
            self.application.add_handler(CommandHandler("analyze", analyze_command))
            self.application.add_handler(CommandHandler("stats", stats_command))
            self.application.add_handler(CommandHandler("keepawake", keepawake_command))
            self.application.add_handler(CommandHandler("traffic", traffic_command))
            self.application.add_handler(CommandHandler("block", block_command))
            self.application.add_handler(CommandHandler("status", status_command))
            self.application.add_handler(CommandHandler("ping", ping_command))

            def run_bot():
                try:
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    self.application.run_polling()
                except Exception as e:
                    logger.error(f"Telegram bot error: {e}")

            thread = threading.Thread(target=run_bot, daemon=True)
            thread.start()

            self.running = True
            logger.info("Telegram bot started")
            return True

        except Exception as e:
            logger.error(f"Telegram bot start error: {e}")
            return False

    def stop(self) -> bool:
        """Stop Telegram bot"""
        if self.application:
            try:
                asyncio.run(self.application.stop())
            except Exception:
                pass
        self.running = False
        return True

    def send_message(self, message: str, channel_id: str = None) -> bool:
        """Send message to Telegram chat"""
        if not TELEGRAM_AVAILABLE or not self.config.token:
            return False

        try:
            chat_id = channel_id or self.config.channel_id
            if not chat_id:
                return False

            bot = Bot(token=self.config.token)
            asyncio.run(bot.send_message(chat_id=chat_id, text=message))
            return True
        except Exception as e:
            logger.error(f"Telegram send message error: {e}")

        return False

    def send_file(self, file_path: str, channel_id: str = None) -> bool:
        """Send file to Telegram chat"""
        if not TELEGRAM_AVAILABLE or not self.config.token:
            return False

        try:
            chat_id = channel_id or self.config.channel_id
            if not chat_id or not os.path.exists(file_path):
                return False

            bot = Bot(token=self.config.token)
            with open(file_path, 'rb') as f:
                asyncio.run(bot.send_document(chat_id=chat_id, document=f))
            return True
        except Exception as e:
            logger.error(f"Telegram send file error: {e}")

        return False


# =====================
# SLACK BOT
# =====================
class SlackBot(PlatformInterface):
    """Slack bot interface"""

    def __init__(self, config: PlatformConfig, engine: IPAnalysisEngine,
                  db: DatabaseManager, keep_awake: KeepAwakeManager,
                  traffic_monitor: TrafficMonitor):
        super().__init__("slack", config, engine, db)
        self.keep_awake = keep_awake
        self.traffic_monitor = traffic_monitor
        self.client = None

    def start(self) -> bool:
        """Start Slack bot"""
        if not SLACK_AVAILABLE:
            logger.error("slack_sdk not installed")
            return False

        if not self.config.token:
            logger.error("Slack token not configured")
            return False

        try:
            self.client = WebClient(token=self.config.token)

            # Test connection
            response = self.client.auth_test()
            if response['ok']:
                logger.info(f"Slack bot connected as {response['user']}")
                self.running = True
                return True
            else:
                logger.error("Slack auth failed")
                return False

        except Exception as e:
            logger.error(f"Slack bot start error: {e}")
            return False

    def stop(self) -> bool:
        """Stop Slack bot"""
        self.running = False
        return True

    def send_message(self, message: str, channel_id: str = None) -> bool:
        """Send message to Slack channel"""
        if not self.client:
            return False

        try:
            channel = channel_id or self.config.channel_id
            if not channel:
                return False

            response = self.client.chat_postMessage(
                channel=channel,
                text=message
            )
            return response['ok']
        except Exception as e:
            logger.error(f"Slack send message error: {e}")
            return False

    def send_file(self, file_path: str, channel_id: str = None) -> bool:
        """Send file to Slack channel"""
        if not self.client:
            return False

        try:
            channel = channel_id or self.config.channel_id
            if not channel or not os.path.exists(file_path):
                return False

            response = self.client.files_upload(
                channels=channel,
                file=file_path
            )
            return response['ok']
        except Exception as e:
            logger.error(f"Slack send file error: {e}")
            return False


# =====================
# WHATSAPP BOT (via Twilio)
# =====================
class WhatsAppBot(PlatformInterface):
    """WhatsApp bot interface via Twilio"""

    def __init__(self, config: PlatformConfig, engine: IPAnalysisEngine,
                  db: DatabaseManager, keep_awake: KeepAwakeManager,
                  traffic_monitor: TrafficMonitor):
        super().__init__("whatsapp", config, engine, db)
        self.keep_awake = keep_awake
        self.traffic_monitor = traffic_monitor
        self.client = None

    def start(self) -> bool:
        """Start WhatsApp interface"""
        if not TWILIO_AVAILABLE:
            logger.error("twilio not installed")
            return False

        account_sid = self.config.additional_config.get('account_sid', '')
        auth_token = self.config.additional_config.get('auth_token', '')

        if not account_sid or not auth_token:
            logger.error("Twilio credentials not configured")
            return False

        try:
            self.client = TwilioClient(account_sid, auth_token)
            logger.info("WhatsApp interface initialized")
            self.running = True
            return True
        except Exception as e:
            logger.error(f"WhatsApp start error: {e}")
            return False

    def stop(self) -> bool:
        """Stop WhatsApp interface"""
        self.running = False
        return True

    def send_message(self, message: str, channel_id: str = None) -> bool:
        """Send WhatsApp message"""
        if not self.client:
            return False

        try:
            from_number = self.config.additional_config.get('from_number', '')
            to_number = channel_id or self.config.channel_id

            if not from_number or not to_number:
                return False

            self.client.messages.create(
                body=message,
                from_=f"whatsapp:{from_number}",
                to=f"whatsapp:{to_number}"
            )
            return True
        except Exception as e:
            logger.error(f"WhatsApp send error: {e}")
            return False

    def send_file(self, file_path: str, channel_id: str = None) -> bool:
        """Send file via WhatsApp"""
        if not self.client or not os.path.exists(file_path):
            return False

        try:
            from_number = self.config.additional_config.get('from_number', '')
            to_number = channel_id or self.config.channel_id

            if not from_number or not to_number:
                return False

            self.client.messages.create(
                body=f"File: {os.path.basename(file_path)}",
                media_url=[file_path],
                from_=f"whatsapp:{from_number}",
                to=f"whatsapp:{to_number}"
            )
            return True
        except Exception as e:
            logger.error(f"WhatsApp send file error: {e}")
            return False


# =====================
# GOOGLE CHAT BOT
# =====================
class GoogleChatBot(PlatformInterface):
    """Google Chat bot interface"""

    def __init__(self, config: PlatformConfig, engine: IPAnalysisEngine,
                  db: DatabaseManager, keep_awake: KeepAwakeManager,
                  traffic_monitor: TrafficMonitor):
        super().__init__("google_chat", config, engine, db)
        self.keep_awake = keep_awake
        self.traffic_monitor = traffic_monitor
        self.service = None

    def start(self) -> bool:
        """Start Google Chat interface"""
        if not GOOGLE_CHAT_AVAILABLE:
            logger.error("Google API libraries not installed")
            return False

        try:
            credentials_file = self.config.additional_config.get(
                'credentials_file', ''
            )

            if credentials_file and os.path.exists(credentials_file):
                credentials = service_account.Credentials.from_service_account_file(
                    credentials_file,
                    scopes=['https://www.googleapis.com/auth/chat.bot']
                )
                self.service = build('chat', 'v1', credentials=credentials)
                logger.info("Google Chat interface initialized")
                self.running = True
                return True
            else:
                logger.error("Google Chat credentials not configured")
                return False

        except Exception as e:
            logger.error(f"Google Chat start error: {e}")
            return False

    def stop(self) -> bool:
        """Stop Google Chat interface"""
        self.running = False
        return True

    def send_message(self, message: str, channel_id: str = None) -> bool:
        """Send message to Google Chat space"""
        if not self.service:
            return False

        try:
            space = channel_id or self.config.channel_id
            if not space:
                return False

            parent = f"spaces/{space}"
            self.service.spaces().messages().create(
                parent=parent,
                body={"text": message}
            ).execute()
            return True
        except Exception as e:
            logger.error(f"Google Chat send error: {e}")
            return False

    def send_file(self, file_path: str, channel_id: str = None) -> bool:
        """Send file to Google Chat space"""
        logger.warning("Google Chat file sending not fully implemented")
        return False


# =====================
# WEB APP
# =====================
class WebApp:
    """Flask-based web application"""

    def __init__(self, config: PlatformConfig, engine: IPAnalysisEngine,
                  db: DatabaseManager, keep_awake: KeepAwakeManager,
                  traffic_monitor: TrafficMonitor):
        self.config = config
        self.engine = engine
        self.db = db
        self.keep_awake = keep_awake
        self.traffic_monitor = traffic_monitor
        self.app = None
        self.running = False

    def create_app(self):
        """Create Flask application"""
        if not FLASK_AVAILABLE:
            logger.error("Flask not installed")
            return None

        self.app = Flask(__name__,
                         template_folder=TEMPLATES_DIR,
                         static_folder=STATIC_DIR)
        self.app.secret_key = self.config.additional_config.get(
            'secret_key', 'red-bullfrog-secret-key'
        )

        if FLASK_AVAILABLE:
            CORS(self.app)

        # Create HTML template
        self._create_templates()

        @self.app.route('/')
        def index():
            return self._render_dashboard()

        @self.app.route('/api/status')
        def api_status():
            stats = self.db.get_statistics()
            keep_awake = self.keep_awake.get_status()
            traffic = self.traffic_monitor.get_status()

            return jsonify({
                'statistics': stats,
                'keep_awake': keep_awake,
                'traffic_monitor': {
                    'running': traffic['running']
                },
                'timestamp': datetime.now().isoformat()
            })

        @self.app.route('/api/analyze', methods=['POST'])
        def api_analyze():
            data = request.get_json()
            target = data.get('target', '')

            if not target:
                return jsonify({'success': False, 'error': 'No target provided'})

            result, reports = self.engine.analyze_ip(
                target, generate_report=True,
                report_format="both", platform="web"
            )

            return jsonify({
                'success': result.success,
                'error': result.error,
                'result': result.to_dict() if result.success else None,
                'reports': reports
            })

        @self.app.route('/api/keepawake', methods=['POST'])
        def api_keepawake():
            data = request.get_json()
            action = data.get('action', 'status')

            if action == 'start':
                self.keep_awake.start(data.get('mode'))
                return jsonify({'success': True, 'status': self.keep_awake.get_status()})
            elif action == 'stop':
                self.keep_awake.stop()
                return jsonify({'success': True, 'status': self.keep_awake.get_status()})
            else:
                return jsonify({'success': True, 'status': self.keep_awake.get_status()})

        @self.app.route('/api/traffic')
        def api_traffic():
            analysis = self.traffic_monitor.analyze_traffic()
            return jsonify({
                'success': True,
                'analysis': analysis.to_dict()
            })

        @self.app.route('/api/block', methods=['POST'])
        def api_block():
            data = request.get_json()
            ip = data.get('ip', '')
            reason = data.get('reason', 'Manual block')

            try:
                ipaddress.ip_address(ip)
            except ValueError:
                return jsonify({'success': False, 'error': 'Invalid IP'})

            success = self.db.block_ip(ip, reason, 'web')
            return jsonify({'success': success})

        @self.app.route('/api/blocked')
        def api_blocked():
            blocked = self.db.get_blocked_ips()
            return jsonify({'success': True, 'blocked': blocked})

        @self.app.route('/api/analyses')
        def api_analyses():
            analyses = self.db.get_recent_analyses(20)
            return jsonify({'success': True, 'analyses': analyses})

        @self.app.route('/api/alerts')
        def api_alerts():
            alerts = self.db.get_unacknowledged_alerts(50)
            return jsonify({'success': True, 'alerts': alerts})

        @self.app.route('/api/report/<int:analysis_id>')
        def api_report(analysis_id):
            try:
                self.db.cursor.execute(
                    'SELECT report_path FROM ip_analysis WHERE id = ?',
                    (analysis_id,)
                )
                row = self.db.cursor.fetchone()
                if row and row['report_path'] and os.path.exists(row['report_path']):
                    return send_file(row['report_path'])
            except Exception as e:
                logger.error(f"Report download error: {e}")

            return jsonify({'success': False, 'error': 'Report not found'})

        return self.app

    def _create_templates(self):
        """Create HTML templates"""
        template_path = os.path.join(TEMPLATES_DIR, 'dashboard.html')

        html = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🐸 RED-BULLFROG Dashboard</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            color: #eee;
            min-height: 100vh;
            padding: 20px;
        }
        .container { max-width: 1400px; margin: 0 auto; }
        .header {
            text-align: center;
            padding: 30px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            border-radius: 15px;
            margin-bottom: 30px;
        }
        .header h1 { font-size: 2.5em; margin-bottom: 10px; }
        .grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        .card {
            background: rgba(255,255,255,0.05);
            border-radius: 12px;
            padding: 20px;
            border: 1px solid rgba(255,255,255,0.1);
        }
        .card h2 {
            font-size: 1.2em;
            margin-bottom: 15px;
            color: #667eea;
        }
        .stat {
            display: flex;
            justify-content: space-between;
            padding: 10px 0;
            border-bottom: 1px solid rgba(255,255,255,0.1);
        }
        .stat:last-child { border-bottom: none; }
        .stat-value { font-weight: bold; color: #96ceb4; }
        input, button {
            width: 100%;
            padding: 12px;
            border-radius: 8px;
            border: 1px solid rgba(255,255,255,0.2);
            background: rgba(255,255,255,0.1);
            color: #eee;
            font-size: 1em;
            margin-bottom: 10px;
        }
        button {
            background: #667eea;
            border: none;
            cursor: pointer;
            font-weight: bold;
            transition: all 0.3s;
        }
        button:hover { background: #764ba2; transform: translateY(-2px); }
        .status-on { color: #6bcf7f; }
        .status-off { color: #ff6b6b; }
        .result-box {
            background: rgba(0,0,0,0.3);
            border-radius: 8px;
            padding: 15px;
            margin-top: 15px;
            max-height: 400px;
            overflow-y: auto;
        }
        pre {
            white-space: pre-wrap;
            word-wrap: break-word;
            font-size: 0.9em;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🐸 RED-BULLFROG</h1>
            <p>Advanced Cybersecurity Tool Dashboard</p>
        </div>

        <div class="grid">
            <div class="card">
                <h2>📊 Statistics</h2>
                <div id="statistics">
                    <div class="stat">
                        <span>Total Analyses</span>
                        <span class="stat-value" id="total-analyses">-</span>
                    </div>
                    <div class="stat">
                        <span>Blocked IPs</span>
                        <span class="stat-value" id="blocked-ips">-</span>
                    </div>
                    <div class="stat">
                        <span>Pending Alerts</span>
                        <span class="stat-value" id="pending-alerts">-</span>
                    </div>
                    <div class="stat">
                        <span>Monitored IPs</span>
                        <span class="stat-value" id="monitored-ips">-</span>
                    </div>
                </div>
            </div>

            <div class="card">
                <h2>🖥️ Keep-Awake</h2>
                <div class="stat">
                    <span>Status</span>
                    <span id="keep-awake-status" class="status-off">Loading...</span>
                </div>
                <div class="stat">
                    <span>Mode</span>
                    <span id="keep-awake-mode">-</span>
                </div>
                <div class="stat">
                    <span>Duration</span>
                    <span id="keep-awake-duration">-</span>
                </div>
                <br>
                <button onclick="controlKeepAwake('start')">▶️ Start</button>
                <button onclick="controlKeepAwake('stop')">⏹️ Stop</button>
            </div>

            <div class="card">
                <h2>🌐 Traffic Monitor</h2>
                <div class="stat">
                    <span>Status</span>
                    <span id="traffic-status" class="status-off">Loading...</span>
                </div>
                <button onclick="getTrafficAnalysis()">🔍 Analyze Traffic</button>
                <div class="result-box" id="traffic-result" style="display:none;"></div>
            </div>
        </div>

        <div class="grid">
            <div class="card">
                <h2>🔍 IP Analysis</h2>
                <input type="text" id="ip-input" placeholder="Enter IP address or hostname">
                <button onclick="analyzeIP()">Analyze IP</button>
                <div class="result-box" id="analysis-result" style="display:none;"></div>
            </div>

            <div class="card">
                <h2>🛡️ Security</h2>
                <input type="text" id="block-ip" placeholder="IP to block">
                <input type="text" id="block-reason" placeholder="Reason">
                <button onclick="blockIP()">Block IP</button>
                <div class="result-box" id="block-result" style="display:none;"></div>
            </div>
        </div>
    </div>

    <script>
        async function updateStatus() {
            try {
                const response = await fetch('/api/status');
                const data = await response.json();

                document.getElementById('total-analyses').textContent =
                    data.statistics.total_analyses || 0;
                document.getElementById('blocked-ips').textContent =
                    data.statistics.blocked_ips || 0;
                document.getElementById('pending-alerts').textContent =
                    data.statistics.pending_alerts || 0;
                document.getElementById('monitored-ips').textContent =
                    data.statistics.monitored_ips || 0;

                const kaStatus = document.getElementById('keep-awake-status');
                if (data.keep_awake.enabled) {
                    kaStatus.textContent = '✅ Active';
                    kaStatus.className = 'status-on';
                } else {
                    kaStatus.textContent = '❌ Inactive';
                    kaStatus.className = 'status-off';
                }
                document.getElementById('keep-awake-mode').textContent =
                    data.keep_awake.mode || '-';
                document.getElementById('keep-awake-duration').textContent =
                    (data.keep_awake.duration_seconds || 0) + 's';

                const trafficStatus = document.getElementById('traffic-status');
                if (data.traffic_monitor.running) {
                    trafficStatus.textContent = '✅ Running';
                    trafficStatus.className = 'status-on';
                } else {
                    trafficStatus.textContent = '❌ Stopped';
                    trafficStatus.className = 'status-off';
                }
            } catch (error) {
                console.error('Status update error:', error);
            }
        }

        async function analyzeIP() {
            const target = document.getElementById('ip-input').value;
            if (!target) return;

            const resultBox = document.getElementById('analysis-result');
            resultBox.style.display = 'block';
            resultBox.innerHTML = '<pre>Analyzing...</pre>';

            try {
                const response = await fetch('/api/analyze', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({target: target})
                });
                const data = await response.json();

                if (data.success) {
                    resultBox.innerHTML = '<pre>' +
                        JSON.stringify(data.result, null, 2) + '</pre>';
                } else {
                    resultBox.innerHTML = '<pre>Error: ' + data.error + '</pre>';
                }
            } catch (error) {
                resultBox.innerHTML = '<pre>Error: ' + error.message + '</pre>';
            }
        }

        async function controlKeepAwake(action) {
            try {
                const response = await fetch('/api/keepawake', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({action: action})
                });
                await updateStatus();
            } catch (error) {
                console.error('Keep-awake control error:', error);
            }
        }

        async function getTrafficAnalysis() {
            const resultBox = document.getElementById('traffic-result');
            resultBox.style.display = 'block';
            resultBox.innerHTML = '<pre>Analyzing traffic...</pre>';

            try {
                const response = await fetch('/api/traffic');
                const data = await response.json();

                if (data.success) {
                    resultBox.innerHTML = '<pre>' +
                        JSON.stringify(data.analysis, null, 2) + '</pre>';
                } else {
                    resultBox.innerHTML = '<pre>Error: ' + data.error + '</pre>';
                }
            } catch (error) {
                resultBox.innerHTML = '<pre>Error: ' + error.message + '</pre>';
            }
        }

        async function blockIP() {
            const ip = document.getElementById('block-ip').value;
            const reason = document.getElementById('block-reason').value || 'Manual block';
            if (!ip) return;

            const resultBox = document.getElementById('block-result');
            resultBox.style.display = 'block';

            try {
                const response = await fetch('/api/block', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({ip: ip, reason: reason})
                });
                const data = await response.json();

                if (data.success) {
                    resultBox.innerHTML = '<pre>✅ IP ' + ip + ' blocked</pre>';
                } else {
                    resultBox.innerHTML = '<pre>❌ ' + data.error + '</pre>';
                }
            } catch (error) {
                resultBox.innerHTML = '<pre>Error: ' + error.message + '</pre>';
            }
        }

        // Update status every 5 seconds
        setInterval(updateStatus, 5000);
        updateStatus();
    </script>
</body>
</html>'''

        with open(template_path, 'w', encoding='utf-8') as f:
            f.write(html)

    def _render_dashboard(self):
        """Render dashboard HTML"""
        template_path = os.path.join(TEMPLATES_DIR, 'dashboard.html')
        if os.path.exists(template_path):
            with open(template_path, 'r', encoding='utf-8') as f:
                return f.read()
        return "Dashboard template not found"

    def start(self) -> bool:
        """Start web application"""
        if not FLASK_AVAILABLE:
            logger.error("Flask not installed")
            return False

        try:
            if not self.app:
                self.create_app()

            if not self.app:
                return False

            host = self.config.additional_config.get('host', '0.0.0.0')
            port = self.config.additional_config.get('port', 5000)

            def run_app():
                self.app.run(host=host, port=port, debug=False, use_reloader=False)

            thread = threading.Thread(target=run_app, daemon=True)
            thread.start()

            self.running = True
            logger.info(f"Web app started on http://{host}:{port}")
            return True

        except Exception as e:
            logger.error(f"Web app start error: {e}")
            return False

    def stop(self) -> bool:
        """Stop web application"""
        self.running = False
        return True


# =====================
# CONFIGURATION MANAGER
# =====================
class ConfigManager:
    """Manage configuration settings"""

    @staticmethod
    def load_config() -> RedBullfrogConfig:
        """Load configuration from file"""
        config = RedBullfrogConfig()

        try:
            if os.path.exists(CONFIG_FILE):
                with open(CONFIG_FILE, 'r') as f:
                    data = json.load(f)

                    # Discord config
                    if 'discord' in data:
                        config.discord = PlatformConfig(**data['discord'])

                    # Telegram config
                    if 'telegram' in data:
                        config.telegram = PlatformConfig(**data['telegram'])

                    # WhatsApp config
                    if 'whatsapp' in data:
                        config.whatsapp = PlatformConfig(**data['whatsapp'])

                    # Slack config
                    if 'slack' in data:
                        config.slack = PlatformConfig(**data['slack'])

                    # Google Chat config
                    if 'google_chat' in data:
                        config.google_chat = PlatformConfig(**data['google_chat'])

                    # Web config
                    if 'web' in data:
                        config.web = PlatformConfig(**data['web'])

                    # Other settings
                    config.keep_awake_enabled = data.get('keep_awake_enabled', True)
                    config.keep_awake_mode = data.get('keep_awake_mode', 'combined')
                    config.keep_awake_interval = data.get('keep_awake_interval', 30)
                    config.auto_block_threshold = data.get('auto_block_threshold', 5)
                    config.scan_timeout = data.get('scan_timeout', 30)
                    config.max_traceroute_hops = data.get('max_traceroute_hops', 30)
                    config.monitoring_duration = data.get('monitoring_duration', 60)
                    config.report_format = data.get('report_format', 'both')
                    config.generate_graphics = data.get('generate_graphics', True)
                    config.monitored_ips = data.get('monitored_ips', [])
                    config.alert_on_suspicious = data.get('alert_on_suspicious', True)

        except Exception as e:
            logger.error(f"Failed to load config: {e}")

        return config

    @staticmethod
    def save_config(config: RedBullfrogConfig) -> bool:
        """Save configuration to file"""
        try:
            with open(CONFIG_FILE, 'w') as f:
                json.dump(config.to_dict(), f, indent=4)

            logger.info("Configuration saved successfully")
            return True

        except Exception as e:
            logger.error(f"Failed to save config: {e}")
            return False


# =====================
# COMMAND PROCESSOR
# =====================
class CommandProcessor:
    """Processes all commands from any platform"""

    def __init__(self, engine: IPAnalysisEngine, db: DatabaseManager,
                  keep_awake: KeepAwakeManager, traffic_monitor: TrafficMonitor):
        self.engine = engine
        self.db = db
        self.keep_awake = keep_awake
        self.traffic_monitor = traffic_monitor

    def process_command(self, command: str, args: List[str],
                         platform: str = "cli",
                         user_id: str = "local",
                         user_name: str = "local") -> CommandResult:
        """Process a command and return result"""
        start_time = time.time()
        command = command.lower()

        try:
            if command == "analyze":
                if not args:
                    return CommandResult(False, "Usage: analyze <ip>")

                target = args[0]
                result, reports = self.engine.analyze_ip(
                    target, generate_report=True,
                    report_format="both", platform=platform
                )

                execution_time = int((time.time() - start_time) * 1000)
                self.db.log_command(user_id, user_name, platform,
                                     "analyze", target, result.success,
                                     execution_time)

                if result.success:
                    return CommandResult(
                        True,
                        f"Analysis completed for {target}",
                        data=result.to_dict(),
                        files=list(reports.values())
                    )
                else:
                    return CommandResult(False, f"Analysis failed: {result.error}")

            elif command == "stats":
                if not args:
                    return CommandResult(False, "Usage: stats <ip>")

                target = args[0]
                graphics_files = self.engine.generate_security_statistics(target)

                if graphics_files:
                    return CommandResult(
                        True,
                        f"Statistics generated for {target}",
                        files=list(graphics_files.values())
                    )
                else:
                    return CommandResult(False, f"No statistics found for {target}")

            elif command == "quick":
                if not args:
                    return CommandResult(False, "Usage: quick <ip>")

                target = args[0]
                port_scan = self.engine.scan_ports(target)

                if port_scan.get('success'):
                    open_ports = port_scan.get('open_ports', [])
                    return CommandResult(
                        True,
                        f"Found {len(open_ports)} open ports",
                        data=port_scan
                    )
                else:
                    return CommandResult(False, "Port scan failed")

            elif command == "ping":
                if not args:
                    return CommandResult(False, "Usage: ping <ip>")

                target = args[0]
                result = self.engine.ping_target(target)

                if result.get('success'):
                    return CommandResult(
                        True,
                        f"Ping successful: avg {result.get('avg_rtt')}ms",
                        data=result
                    )
                else:
                    return CommandResult(False, "Ping failed")

            elif command == "geo":
                if not args:
                    return CommandResult(False, "Usage: geo <ip>")

                target = args[0]
                geo = self.engine.get_geolocation(target)

                if geo.get('success'):
                    return CommandResult(
                        True,
                        f"Location: {geo.get('country')}, {geo.get('city')}",
                        data=geo
                    )
                else:
                    return CommandResult(False, "Geolocation failed")

            elif command == "keepawake":
                action = args[0].lower() if args else "status"

                if action == "start":
                    self.keep_awake.start()
                    return CommandResult(
                        True,
                        "Keep-awake started",
                        data=self.keep_awake.get_status()
                    )
                elif action == "stop":
                    self.keep_awake.stop()
                    return CommandResult(
                        True,
                        "Keep-awake stopped",
                        data=self.keep_awake.get_status()
                    )
                else:
                    return CommandResult(
                        True,
                        "Keep-awake status",
                        data=self.keep_awake.get_status()
                    )

            elif command == "traffic":
                action = args[0].lower() if args else "snapshot"

                if action == "analysis":
                    analysis = self.traffic_monitor.analyze_traffic()
                    return CommandResult(
                        True,
                        f"Traffic analysis complete",
                        data=analysis.to_dict()
                    )
                elif action == "monitor":
                    if self.traffic_monitor.running:
                        self.traffic_monitor.stop()
                        return CommandResult(True, "Traffic monitoring stopped")
                    else:
                        self.traffic_monitor.start()
                        return CommandResult(True, "Traffic monitoring started")
                else:
                    connections = self.traffic_monitor.get_live_connections(20)
                    return CommandResult(
                        True,
                        f"Live connections: {len(connections)}",
                        data={"connections": connections}
                    )

            elif command == "block":
                if not args:
                    return CommandResult(False, "Usage: block <ip> [reason]")

                ip = args[0]
                reason = ' '.join(args[1:]) if len(args) > 1 else "Manual block"

                try:
                    ipaddress.ip_address(ip)
                except ValueError:
                    return CommandResult(False, f"Invalid IP: {ip}")

                success = self.db.block_ip(ip, reason,
                                            f"{platform}:{user_name}")
                if success:
                    return CommandResult(True, f"IP {ip} blocked")
                else:
                    return CommandResult(False, f"Failed to block {ip}")

            elif command == "unblock":
                if not args:
                    return CommandResult(False, "Usage: unblock <ip>")

                ip = args[0]
                success = self.db.unblock_ip(ip)
                if success:
                    return CommandResult(True, f"IP {ip} unblocked")
                else:
                    return CommandResult(False, f"Failed to unblock {ip}")

            elif command == "blocked":
                blocked = self.db.get_blocked_ips(active_only=True)
                return CommandResult(
                    True,
                    f"Blocked IPs: {len(blocked)}",
                    data={"blocked": blocked}
                )

            elif command == "monitor":
                if not args:
                    return CommandResult(False, "Usage: monitor <ip> [label]")

                ip = args[0]
                label = ' '.join(args[1:]) if len(args) > 1 else ""

                try:
                    ipaddress.ip_address(ip)
                except ValueError:
                    return CommandResult(False, f"Invalid IP: {ip}")

                success = self.db.add_monitored_ip(ip, label,
                                                    f"{platform}:{user_name}")
                if success:
                    return CommandResult(True, f"IP {ip} added to monitoring")
                else:
                    return CommandResult(False, f"Failed to add {ip}")

            elif command == "status":
                stats = self.db.get_statistics()
                keep_awake_status = self.keep_awake.get_status()

                return CommandResult(
                    True,
                    "System status",
                    data={
                        "statistics": stats,
                        "keep_awake": keep_awake_status,
                        "traffic_monitor": self.traffic_monitor.running
                    }
                )

            elif command == "alerts":
                alerts = self.db.get_unacknowledged_alerts(50)
                return CommandResult(
                    True,
                    f"Unacknowledged alerts: {len(alerts)}",
                    data={"alerts": alerts}
                )

            elif command == "list":
                analyses = self.db.get_recent_analyses(10)
                return CommandResult(
                    True,
                    f"Recent analyses: {len(analyses)}",
                    data={"analyses": analyses}
                )

            else:
                return CommandResult(False, f"Unknown command: {command}")

        except Exception as e:
            logger.error(f"Command processing error: {e}")
            return CommandResult(False, f"Error: {str(e)}")


# =====================
# MAIN APPLICATION
# =====================
class RedBullfrogApp:
    """Main application class"""

    def __init__(self):
        self.config = ConfigManager.load_config()
        self.db = DatabaseManager()
        self.engine = IPAnalysisEngine(self.config, self.db)
        self.keep_awake = KeepAwakeManager(self.config, self.db)
        self.traffic_monitor = TrafficMonitor(self.config, self.db)
        self.command_processor = CommandProcessor(
            self.engine, self.db, self.keep_awake, self.traffic_monitor
        )

        # Platform interfaces
        self.discord_bot = None
        self.telegram_bot = None
        self.slack_bot = None
        self.whatsapp_bot = None
        self.google_chat_bot = None
        self.web_app = None

        self.running = True

        # Setup signal handlers
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)

    def _signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        print(f"\n{Colors.YELLOW}Shutting down...{Colors.RESET}")
        self.running = False

    def print_banner(self):
        """Print application banner"""
        banner = f"""
{Colors.CYAN}╔═══════════════════════════════════════════════════════════════════════════════╗
║{Colors.WHITE}                                                                               {Colors.CYAN}║
║{Colors.WHITE}                    🐸 RED-BULLFROG v1.0.0                                   {Colors.CYAN}║
║{Colors.WHITE}        Advanced Cybersecurity Tool with Keep-Awake & Traffic Monitor           {Colors.CYAN}║
║{Colors.WHITE}                                                                               {Colors.CYAN}║
╠═══════════════════════════════════════════════════════════════════════════════╣
║{Colors.GREEN}  FEATURES:                                                                  {Colors.CYAN}║
║{Colors.GREEN}  • Keep computer awake (mouse/keyboard/system)                              {Colors.CYAN}║
║{Colors.GREEN}  • Network traffic monitoring & analysis                                    {Colors.CYAN}║
║{Colors.GREEN}  • Complete IP analysis with reports                                        {Colors.CYAN}║
║{Colors.GREEN}  • Multi-platform commands (Discord, Telegram, Slack, WhatsApp, Web)        {Colors.CYAN}║
║{Colors.GREEN}  • Automatic report generation & distribution                               {Colors.CYAN}║
║{Colors.WHITE}                                                                               {Colors.CYAN}║
╠═══════════════════════════════════════════════════════════════════════════════╣
║{Colors.YELLOW}  QUICK COMMANDS:                                                            {Colors.CYAN}║
║{Colors.YELLOW}  help              - Show all commands                                      {Colors.CYAN}║
║{Colors.YELLOW}  analyze <ip>      - Complete IP analysis with report                       {Colors.CYAN}║
║{Colors.YELLOW}  keepawake start   - Keep computer awake                                   {Colors.CYAN}║
║{Colors.YELLOW}  traffic           - Network traffic snapshot                               {Colors.CYAN}║
║{Colors.YELLOW}  status            - System status                                          {Colors.CYAN}║
╚═══════════════════════════════════════════════════════════════════════════════╝{Colors.RESET}
        """
        print(banner)

    def setup_configuration(self):
        """Interactive configuration setup"""
        print(f"\n{Colors.CYAN}{'='*60}{Colors.RESET}")
        print(f"{Colors.CYAN}RED-BULLFROG Configuration Setup{Colors.RESET}")
        print(f"{Colors.CYAN}{'='*60}{Colors.RESET}")

        # Discord setup
        setup_discord = input(
            f"\n{Colors.YELLOW}Setup Discord bot? (y/n): {Colors.RESET}"
        ).strip().lower()
        if setup_discord == 'y':
            self.config.discord.enabled = True
            self.config.discord.token = input(
                f"{Colors.YELLOW}Enter Discord bot token: {Colors.RESET}"
            ).strip()
            self.config.discord.channel_id = input(
                f"{Colors.YELLOW}Enter channel ID (optional): {Colors.RESET}"
            ).strip()

        # Telegram setup
        setup_telegram = input(
            f"\n{Colors.YELLOW}Setup Telegram bot? (y/n): {Colors.RESET}"
        ).strip().lower()
        if setup_telegram == 'y':
            self.config.telegram.enabled = True
            self.config.telegram.token = input(
                f"{Colors.YELLOW}Enter Telegram bot token: {Colors.RESET}"
            ).strip()
            self.config.telegram.channel_id = input(
                f"{Colors.YELLOW}Enter Telegram chat ID (optional): {Colors.RESET}"
            ).strip()

        # Slack setup
        setup_slack = input(
            f"\n{Colors.YELLOW}Setup Slack bot? (y/n): {Colors.RESET}"
        ).strip().lower()
        if setup_slack == 'y':
            self.config.slack.enabled = True
            self.config.slack.token = input(
                f"{Colors.YELLOW}Enter Slack bot token: {Colors.RESET}"
            ).strip()
            self.config.slack.channel_id = input(
                f"{Colors.YELLOW}Enter Slack channel ID: {Colors.RESET}"
            ).strip()

        # WhatsApp setup
        setup_whatsapp = input(
            f"\n{Colors.YELLOW}Setup WhatsApp (Twilio)? (y/n): {Colors.RESET}"
        ).strip().lower()
        if setup_whatsapp == 'y':
            self.config.whatsapp.enabled = True
            account_sid = input(
                f"{Colors.YELLOW}Enter Twilio Account SID: {Colors.RESET}"
            ).strip()
            auth_token = input(
                f"{Colors.YELLOW}Enter Twilio Auth Token: {Colors.RESET}"
            ).strip()
            from_number = input(
                f"{Colors.YELLOW}Enter Twilio WhatsApp number (from): {Colors.RESET}"
            ).strip()
            self.config.whatsapp.channel_id = input(
                f"{Colors.YELLOW}Enter WhatsApp recipient number: {Colors.RESET}"
            ).strip()
            self.config.whatsapp.additional_config = {
                "account_sid": account_sid,
                "auth_token": auth_token,
                "from_number": from_number
            }

        # Google Chat setup
        setup_gchat = input(
            f"\n{Colors.YELLOW}Setup Google Chat? (y/n): {Colors.RESET}"
        ).strip().lower()
        if setup_gchat == 'y':
            self.config.google_chat.enabled = True
            creds_file = input(
                f"{Colors.YELLOW}Enter path to Google credentials JSON: {Colors.RESET}"
            ).strip()
            self.config.google_chat.channel_id = input(
                f"{Colors.YELLOW}Enter Google Chat space ID: {Colors.RESET}"
            ).strip()
            self.config.google_chat.additional_config = {
                "credentials_file": creds_file
            }

        # Web app setup
        setup_web = input(
            f"\n{Colors.YELLOW}Enable web dashboard? (y/n) [y]: {Colors.RESET}"
        ).strip().lower()
        if setup_web != 'n':
            self.config.web.enabled = True
            port = input(
                f"{Colors.YELLOW}Web app port [5000]: {Colors.RESET}"
            ).strip() or "5000"
            self.config.web.additional_config = {
                "host": "0.0.0.0",
                "port": int(port)
            }

        # Keep-awake settings
        print(f"\n{Colors.CYAN}Keep-Awake Settings:{Colors.RESET}")
        mode = input(
            f"{Colors.YELLOW}Keep-awake mode (mouse/keyboard/system/combined) "
            f"[combined]: {Colors.RESET}"
        ).strip() or "combined"
        self.config.keep_awake_mode = mode

        interval = input(
            f"{Colors.YELLOW}Activity interval in seconds [30]: {Colors.RESET}"
        ).strip() or "30"
        self.config.keep_awake_interval = int(interval)

        # Report settings
        print(f"\n{Colors.CYAN}Report Settings:{Colors.RESET}")
        print("1. PDF only")
        print("2. HTML only")
        print("3. Both PDF and HTML")
        choice = input(
            f"{Colors.YELLOW}Choose report format (1-3) [3]: {Colors.RESET}"
        ).strip() or "3"
        if choice == "1":
            self.config.report_format = "pdf"
        elif choice == "2":
            self.config.report_format = "html"
        else:
            self.config.report_format = "both"

        # Save config
        ConfigManager.save_config(self.config)
        print(f"{Colors.GREEN}✅ Configuration saved!{Colors.RESET}")

    def start_platforms(self):
        """Start all enabled platform interfaces"""
        started = []

        # Discord
        if self.config.discord.enabled and self.config.discord.token:
            try:
                self.discord_bot = DiscordBot(
                    self.config.discord, self.engine, self.db,
                    self.keep_awake, self.traffic_monitor
                )
                if self.discord_bot.start():
                    started.append("Discord")
            except Exception as e:
                logger.error(f"Discord start error: {e}")

        # Telegram
        if self.config.telegram.enabled and self.config.telegram.token:
            try:
                self.telegram_bot = TelegramBot(
                    self.config.telegram, self.engine, self.db,
                    self.keep_awake, self.traffic_monitor
                )
                if self.telegram_bot.start():
                    started.append("Telegram")
            except Exception as e:
                logger.error(f"Telegram start error: {e}")

        # Slack
        if self.config.slack.enabled and self.config.slack.token:
            try:
                self.slack_bot = SlackBot(
                    self.config.slack, self.engine, self.db,
                    self.keep_awake, self.traffic_monitor
                )
                if self.slack_bot.start():
                    started.append("Slack")
            except Exception as e:
                logger.error(f"Slack start error: {e}")

        # WhatsApp
        if self.config.whatsapp.enabled:
            try:
                self.whatsapp_bot = WhatsAppBot(
                    self.config.whatsapp, self.engine, self.db,
                    self.keep_awake, self.traffic_monitor
                )
                if self.whatsapp_bot.start():
                    started.append("WhatsApp")
            except Exception as e:
                logger.error(f"WhatsApp start error: {e}")

        # Google Chat
        if self.config.google_chat.enabled:
            try:
                self.google_chat_bot = GoogleChatBot(
                    self.config.google_chat, self.engine, self.db,
                    self.keep_awake, self.traffic_monitor
                )
                if self.google_chat_bot.start():
                    started.append("Google Chat")
            except Exception as e:
                logger.error(f"Google Chat start error: {e}")

        # Web App
        if self.config.web.enabled:
            try:
                self.web_app = WebApp(
                    self.config.web, self.engine, self.db,
                    self.keep_awake, self.traffic_monitor
                )
                if self.web_app.start():
                    started.append("Web App")
            except Exception as e:
                logger.error(f"Web app start error: {e}")

        if started:
            print(f"{Colors.GREEN}✅ Platforms started: {', '.join(started)}{Colors.RESET}")
        else:
            print(f"{Colors.YELLOW}⚠️ No platforms configured. Running in CLI mode only.{Colors.RESET}")

        return started

    def stop_platforms(self):
        """Stop all platform interfaces"""
        if self.discord_bot:
            self.discord_bot.stop()
        if self.telegram_bot:
            self.telegram_bot.stop()
        if self.slack_bot:
            self.slack_bot.stop()
        if self.whatsapp_bot:
            self.whatsapp_bot.stop()
        if self.google_chat_bot:
            self.google_chat_bot.stop()
        if self.web_app:
            self.web_app.stop()

    def process_cli_command(self, command_str: str):
        """Process a CLI command"""
        parts = command_str.strip().split()
        if not parts:
            return

        command = parts[0].lower()
        args = parts[1:]

        if command == "help":
            self.print_help()
        elif command == "config":
            self.setup_configuration()
        elif command == "clear":
            os.system('cls' if os.name == 'nt' else 'clear')
            self.print_banner()
        elif command == "exit" or command == "quit":
            self.running = False
            print(f"{Colors.YELLOW}Goodbye!{Colors.RESET}")
        else:
            result = self.command_processor.process_command(
                command, args, platform="cli"
            )

            if result.success:
                print(f"{Colors.GREEN}✅ {result.message}{Colors.RESET}")
                if result.data:
                    self.print_command_data(command, result.data)
                if result.files:
                    print(f"{Colors.CYAN}Files:{Colors.RESET}")
                    for f in result.files:
                        print(f"  • {f}")
            else:
                print(f"{Colors.RED}❌ {result.message}{Colors.RESET}")

    def print_command_data(self, command: str, data: Dict):
        """Print command result data nicely"""
        if command == "status":
            print(f"\n{Colors.CYAN}System Statistics:{Colors.RESET}")
            stats = data.get('statistics', {})
            print(f"  • Total Analyses: {stats.get('total_analyses', 0)}")
            print(f"  • Blocked IPs: {stats.get('blocked_ips', 0)}")
            print(f"  • Pending Alerts: {stats.get('pending_alerts', 0)}")

            ka = data.get('keep_awake', {})
            print(f"\n{Colors.CYAN}Keep-Awake:{Colors.RESET}")
            print(f"  • Status: {'Active' if ka.get('enabled') else 'Inactive'}")
            print(f"  • Mode: {ka.get('mode', 'N/A')}")
            print(f"  • Duration: {ka.get('duration_seconds', 0)}s")

        elif command == "analyze":
            print(f"\n{Colors.CYAN}Analysis Summary:{Colors.RESET}")
            print(f"  • Target: {data.get('target_ip')}")
            ping = data.get('ping_result', {})
            print(f"  • Ping: {'Online' if ping.get('success') else 'Offline'}")
            geo = data.get('geolocation_result', {})
            print(f"  • Location: {geo.get('country', 'Unknown')}")
            ports = data.get('port_scan_result', {}).get('open_ports', [])
            print(f"  • Open Ports: {len(ports)}")
            sec = data.get('security_status', {})
            print(f"  • Risk Level: {sec.get('risk_level', 'unknown').upper()}")
            print(f"  • Risk Score: {sec.get('risk_score', 0)}")

        elif command == "keepawake":
            print(f"\n{Colors.CYAN}Keep-Awake Status:{Colors.RESET}")
            print(f"  • Enabled: {data.get('enabled')}")
            print(f"  • Mode: {data.get('mode')}")
            print(f"  • Duration: {data.get('duration_seconds', 0)}s")
            print(f"  • Mouse Movements: {data.get('mouse_movements', 0)}")
            print(f"  • Key Presses: {data.get('key_presses', 0)}")

        elif command == "traffic":
            if 'total_connections' in data:
                print(f"\n{Colors.CYAN}Traffic Analysis:{Colors.RESET}")
                print(f"  • Total Connections: {data.get('total_connections')}")
                print(f"  • Active: {data.get('active_connections')}")
                print(f"  • Severity: {data.get('severity', 'normal').upper()}")
                print(f"  • Suspicious: {len(data.get('suspicious_connections', []))}")
            elif 'connections' in data:
                print(f"\n{Colors.CYAN}Live Connections:{Colors.RESET}")
                for conn in data['connections'][:10]:
                    print(f"  • {conn.get('protocol')} {conn.get('status')}: "
                          f"{conn.get('local_address')}:{conn.get('local_port')} → "
                          f"{conn.get('remote_address')}:{conn.get('remote_port')}")

    def print_help(self):
        """Print help message"""
        print(f"\n{Colors.CYAN}{'='*60}{Colors.RESET}")
        print(f"{Colors.CYAN}RED-BULLFROG Commands{Colors.RESET}")
        print(f"{Colors.CYAN}{'='*60}{Colors.RESET}")

        commands = [
            ("help", "Show this help message"),
            ("analyze <ip>", "Complete IP analysis with report"),
            ("stats <ip>", "Generate statistics graphics"),
            ("quick <ip>", "Quick port scan"),
            ("ping <ip>", "Ping target"),
            ("geo <ip>", "Geolocation lookup"),
            ("keepawake start|stop|status", "Control keep-awake"),
            ("traffic [analysis|monitor|snapshot]", "Traffic monitoring"),
            ("block <ip> [reason]", "Block an IP address"),
            ("unblock <ip>", "Unblock an IP address"),
            ("blocked", "List blocked IPs"),
            ("monitor <ip> [label]", "Add IP to monitoring"),
            ("status", "Show system status"),
            ("alerts", "View unacknowledged alerts"),
            ("list", "List recent analyses"),
            ("config", "Configure settings"),
            ("clear", "Clear screen"),
            ("exit", "Exit application"),
        ]

        for cmd, desc in commands:
            print(f"  {Colors.WHITE}{cmd:<40}{Colors.RESET} {Colors.DIM}{desc}{Colors.RESET}")

    def run(self):
        """Main application loop"""
        os.system('cls' if os.name == 'nt' else 'clear')
        self.print_banner()

        # Check if first time setup
        if not os.path.exists(CONFIG_FILE):
            print(f"{Colors.YELLOW}First time setup detected...{Colors.RESET}")
            setup = input(
                f"{Colors.YELLOW}Run configuration wizard? (y/n) [y]: {Colors.RESET}"
            ).strip().lower()
            if setup != 'n':
                self.setup_configuration()

        # Start keep-awake if enabled
        if self.config.keep_awake_enabled:
            self.keep_awake.start()
            print(f"{Colors.GREEN}✅ Keep-awake active in {self.config.keep_awake_mode} mode{Colors.RESET}")

        # Start traffic monitoring
        self.traffic_monitor.start()
        print(f"{Colors.GREEN}✅ Traffic monitoring active{Colors.RESET}")

        # Start platforms
        self.start_platforms()

        # Main CLI loop
        print(f"\n{Colors.CYAN}Enter commands (type 'help' for options){Colors.RESET}")

        while self.running:
            try:
                prompt = f"{Colors.CYAN}[red-bullfrog]{Colors.RESET} "
                command = input(prompt).strip()
                if command:
                    self.process_cli_command(command)

            except KeyboardInterrupt:
                print(f"\n{Colors.YELLOW}Shutting down...{Colors.RESET}")
                self.running = False

            except EOFError:
                self.running = False

            except Exception as e:
                print(f"{Colors.RED}Error: {str(e)}{Colors.RESET}")
                logger.error(f"CLI error: {e}")

        # Cleanup
        self.stop_platforms()
        self.traffic_monitor.stop()
        self.keep_awake.stop()
        self.db.close()

        print(f"\n{Colors.GREEN}RED-BULLFROG shutdown complete.{Colors.RESET}")


# =====================
# MAIN ENTRY POINT
# =====================
def main():
    """Main entry point"""
    try:
        print("Starting RED-BULLFROG v1.0.0...")

        if sys.version_info < (3, 7):
            print("Python 3.7 or higher is required")
            sys.exit(1)

        app = RedBullfrogApp()
        app.run()

    except KeyboardInterrupt:
        print("\nGoodbye!")
    except Exception as e:
        print(f"\nFatal error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
