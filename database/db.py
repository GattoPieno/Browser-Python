"""
Database module for the Antidetect Browser.

This module wraps SQLite operations behind a simple API. It is
responsible for creating the database schema on first use and
providing functions to add, retrieve, update and delete profile
records. Profiles define the configuration used to launch a browser
instance, including user agent, proxy settings and fingerprint
customisations.
"""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from typing import Any, Dict, List, Optional
import threading
import os


DEFAULT_DB_FILE = os.path.join(os.path.dirname(__file__), "profiles.db")


@dataclass
class Profile:
    """Simple dataclass representing a profile entry."""

    id: int
    name: str
    user_agent: str
    resolution_width: int
    resolution_height: int
    canvas_noise: bool
    webgl_vendor: str
    webgl_renderer: str
    disable_webrtc: bool
    fonts: str
    audio_fingerprint: bool
    timezone: str
    latitude: float
    longitude: float
    hardware_concurrency: int
    proxy: str
    proxy_id: Optional[int]  # Link to proxies table
    notes: str
    meta: Optional[str] = None  # JSON string for advanced settings


class Database:
    """
    SQLite wrapper for managing profile data.

    The database schema consists of a single table ``profiles`` which stores
    configuration parameters for each profile. The class is thread-safe
    thanks to an internal lock around the connection.
    """

    def __init__(self, db_file: str = DEFAULT_DB_FILE) -> None:
        self._db_file = db_file
        # The sqlite3 module supports connection sharing across threads
        # provided the check_same_thread flag is disabled.
        self._conn = sqlite3.connect(self._db_file, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._lock = threading.Lock()
        self._create_tables()

    def _create_tables(self) -> None:
        """Create the profiles and proxies tables if they do not already exist."""
        with self._lock:
            c = self._conn.cursor()
            # Profiles table
            c.execute(
                """
                CREATE TABLE IF NOT EXISTS profiles (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    user_agent TEXT NOT NULL,
                    resolution_width INTEGER NOT NULL,
                    resolution_height INTEGER NOT NULL,
                    canvas_noise INTEGER NOT NULL,
                    webgl_vendor TEXT,
                    webgl_renderer TEXT,
                    disable_webrtc INTEGER NOT NULL,
                    fonts TEXT,
                    audio_fingerprint INTEGER NOT NULL,
                    timezone TEXT,
                    latitude REAL,
                    longitude REAL,
                    hardware_concurrency INTEGER,
                    proxy TEXT,
                    proxy_id INTEGER,
                    notes TEXT,
                    meta TEXT,
                    FOREIGN KEY (proxy_id) REFERENCES proxies (id) ON DELETE SET NULL
                )
                """
            )
            # Proxies table
            c.execute(
                """
                CREATE TABLE IF NOT EXISTS proxies (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    host TEXT NOT NULL,
                    port INTEGER NOT NULL,
                    username TEXT,
                    password TEXT,
                    proxy_type TEXT NOT NULL DEFAULT 'http',
                    country TEXT,
                    city TEXT,
                    is_active INTEGER NOT NULL DEFAULT 1,
                    last_checked TEXT,
                    response_time REAL,
                    notes TEXT
                )
                """
            )
            
            # Migration: Add proxy_id column if it doesn't exist
            try:
                c.execute("SELECT proxy_id FROM profiles LIMIT 1")
            except sqlite3.OperationalError:
                # Column doesn't exist, add it
                c.execute("ALTER TABLE profiles ADD COLUMN proxy_id INTEGER")
            
            # Migration: Add meta column if it doesn't exist
            try:
                c.execute("SELECT meta FROM profiles LIMIT 1")
            except sqlite3.OperationalError:
                # Column doesn't exist, add it
                c.execute("ALTER TABLE profiles ADD COLUMN meta TEXT")
                
            self._conn.commit()

    def add_profile(self, data: Dict[str, Any]) -> int:
        """Insert a new profile record and return its new id."""
        print(f"🔍 Database.add_profile() called with data: {data}")
        with self._lock:
            c = self._conn.cursor()
            fields = [
                "name",
                "user_agent",
                "resolution_width",
                "resolution_height",
                "canvas_noise",
                "webgl_vendor",
                "webgl_renderer",
                "disable_webrtc",
                "fonts",
                "audio_fingerprint",
                "timezone",
                "latitude",
                "longitude",
                "hardware_concurrency",
                "proxy",
                "proxy_id",
                "notes",
                "meta",
            ]
            values = [data.get(field) for field in fields]
            placeholders = ",".join(["?"] * len(fields))
            query = f"INSERT INTO profiles ({','.join(fields)}) VALUES ({placeholders})"
            print(f"🔍 Executing SQL: {query}")
            print(f"🔍 With values: {values}")
            try:
                c.execute(query, values)
                self._conn.commit()
                if c.lastrowid is None:
                    raise RuntimeError("Failed to retrieve last inserted row ID")
                new_id = int(c.lastrowid)
                print(f"✅ Profile inserted successfully with ID: {new_id}")
                return new_id
            except Exception as e:
                print(f"❌ Database error during insert: {e}")
                import traceback
                traceback.print_exc()
                raise

    def get_profiles(self) -> List[Profile]:
        """Return a list of all profiles."""
        with self._lock:
            c = self._conn.cursor()
            c.execute("SELECT * FROM profiles ORDER BY id ASC")
            rows = c.fetchall()
            return [self._row_to_profile(row) for row in rows]

    def get_profile(self, profile_id: int) -> Optional[Profile]:
        """Fetch a single profile by id or return None if not found."""
        with self._lock:
            c = self._conn.cursor()
            c.execute("SELECT * FROM profiles WHERE id = ?", (profile_id,))
            row = c.fetchone()
            return self._row_to_profile(row) if row else None

    def update_profile(self, profile_id: int, data: Dict[str, Any]) -> None:
        """Update the record for a given profile id."""
        with self._lock:
            c = self._conn.cursor()
            fields: List[str] = []
            values: List[Any] = []
            for key, value in data.items():
                fields.append(f"{key} = ?")
                values.append(value)
            if not fields:
                return
            query = f"UPDATE profiles SET {', '.join(fields)} WHERE id = ?"
            values.append(profile_id)
            c.execute(query, values)
            self._conn.commit()

    def delete_profile(self, profile_id: int) -> None:
        """Delete a profile from the database."""
        with self._lock:
            c = self._conn.cursor()
            c.execute("DELETE FROM profiles WHERE id = ?", (profile_id,))
            self._conn.commit()

    def _row_to_profile(self, row: sqlite3.Row) -> Profile:
        """Convert a sqlite row to a Profile dataclass."""
        # Handle proxy_id which might not exist in older databases
        proxy_id = None
        try:
            proxy_id = row["proxy_id"]
        except (KeyError, IndexError):
            pass
        
        # Handle meta which might not exist in older databases
        meta = None
        try:
            meta = row["meta"]
        except (KeyError, IndexError):
            pass
            
        return Profile(
            id=row["id"],
            name=row["name"],
            user_agent=row["user_agent"],
            resolution_width=row["resolution_width"],
            resolution_height=row["resolution_height"],
            canvas_noise=bool(row["canvas_noise"]),
            webgl_vendor=row["webgl_vendor"],
            webgl_renderer=row["webgl_renderer"],
            disable_webrtc=bool(row["disable_webrtc"]),
            fonts=row["fonts"],
            audio_fingerprint=bool(row["audio_fingerprint"]),
            timezone=row["timezone"],
            latitude=row["latitude"],
            longitude=row["longitude"],
            hardware_concurrency=row["hardware_concurrency"],
            proxy=row["proxy"],
            proxy_id=proxy_id,
            notes=row["notes"],
            meta=meta,
        )

    def close(self) -> None:
        """Close the underlying database connection."""
        with self._lock:
            self._conn.close()

    # ===== Proxy Management Methods =====
    
    def add_proxy(self, data: Dict[str, Any]) -> int:
        """Insert a new proxy record and return its id."""
        with self._lock:
            c = self._conn.cursor()
            fields = ["name", "host", "port", "username", "password", "proxy_type", 
                     "country", "city", "is_active", "last_checked", "response_time", "notes"]
            values = [data.get(field) for field in fields]
            placeholders = ",".join(["?"] * len(fields))
            query = f"INSERT INTO proxies ({','.join(fields)}) VALUES ({placeholders})"
            c.execute(query, values)
            self._conn.commit()
            return int(c.lastrowid) if c.lastrowid is not None else 0
    
    def get_proxies(self) -> List[Dict[str, Any]]:
        """Retrieve all proxy records."""
        with self._lock:
            c = self._conn.cursor()
            c.execute("SELECT * FROM proxies ORDER BY id DESC")
            rows = c.fetchall()
            return [dict(row) for row in rows]
    
    def get_proxy(self, proxy_id: int) -> Optional[Dict[str, Any]]:
        """Retrieve a single proxy by id."""
        with self._lock:
            c = self._conn.cursor()
            c.execute("SELECT * FROM proxies WHERE id = ?", (proxy_id,))
            row = c.fetchone()
            return dict(row) if row else None
    
    def update_proxy(self, proxy_id: int, data: Dict[str, Any]) -> None:
        """Update an existing proxy record."""
        with self._lock:
            c = self._conn.cursor()
            fields = ["name", "host", "port", "username", "password", "proxy_type",
                     "country", "city", "is_active", "last_checked", "response_time", "notes"]
            set_clause = ",".join([f"{field} = ?" for field in fields])
            values = [data.get(field) for field in fields] + [proxy_id]
            query = f"UPDATE proxies SET {set_clause} WHERE id = ?"
            c.execute(query, values)
            self._conn.commit()
    
    def delete_proxy(self, proxy_id: int) -> None:
        """Delete a proxy record by id."""
        with self._lock:
            c = self._conn.cursor()
            c.execute("DELETE FROM proxies WHERE id = ?", (proxy_id,))
            self._conn.commit()
    
    def get_active_proxies(self) -> List[Dict[str, Any]]:
        """Retrieve only active proxy records."""
        with self._lock:
            c = self._conn.cursor()
            c.execute("SELECT * FROM proxies WHERE is_active = 1 ORDER BY id DESC")
            rows = c.fetchall()
            return [dict(row) for row in rows]