#!/usr/bin/env python3
"""
Envy - Environment Variable Manager

A production-grade CLI tool for managing environment variables using SQLite.
Supports hierarchical profile inheritance with recursive resolution.

USAGE:
    python envy.py init                           # Initialize database
    python envy.py set <proj> <key> <val>         # Set variable (default profile)
    python envy.py set <proj> <key> <val> --profile <name>  # Set in specific profile
    python envy.py use <proj> [--profile <name>] [--export] # Generate .env file
    python envy.py audit <proj> --compare <p1> <p2>          # Compare two profiles

ARCHITECTURE:
    - Projects contain multiple profiles
    - Profiles can have parent profiles (hierarchical inheritance)
    - Variables are stored per profile with base64 encoding
    - Child profiles override parent variables

SECURITY:
    - Foreign key constraints enabled on all connections
    - All write operations use explicit transactions
    - Values are base64-encoded to prevent casual inspection
"""

import argparse
import base64
import re
import sqlite3
import sys
from typing import Dict, List, Optional, Tuple

# Database file path
DB_PATH = "envy.db"


class DBConnection:
    """Context manager for SQLite database connections with foreign key enforcement."""

    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        self.conn: Optional[sqlite3.Connection] = None

    def __enter__(self) -> sqlite3.Connection:
        """Open connection and enable foreign key constraints."""
        self.conn = sqlite3.connect(self.db_path)
        self.conn.execute("PRAGMA foreign_keys = ON;")
        return self.conn

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Close connection, rollback on exception (explicit transactions handle commits)."""
        if self.conn:
            if exc_type:
                try:
                    self.conn.rollback()  # Safety rollback if explicit rollback wasn't called
                except Exception:
                    pass  # Ignore errors during cleanup
            self.conn.close()
        return False


def init_database() -> None:
    """Initialize the database with required schema (projects, profiles, variables)."""
    try:
        with DBConnection() as conn:
            conn.execute("BEGIN")
            try:
                cursor = conn.cursor()

                # Projects: top-level containers
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS projects (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT UNIQUE NOT NULL
                    )
                """)

                # Profiles: hierarchical configuration sets (can have parent profiles)
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS profiles (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        project_id INTEGER NOT NULL,
                        name TEXT NOT NULL,
                        parent_id INTEGER,
                        FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE,
                        FOREIGN KEY (parent_id) REFERENCES profiles(id) ON DELETE SET NULL,
                        UNIQUE(project_id, name)
                    )
                """)

                # Variables: key-value pairs per profile (base64 encoded values)
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS variables (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        profile_id INTEGER NOT NULL,
                        key TEXT NOT NULL,
                        value TEXT NOT NULL,
                        FOREIGN KEY (profile_id) REFERENCES profiles(id) ON DELETE CASCADE,
                        UNIQUE(profile_id, key)
                    )
                """)

                # Index for fast variable lookups
                cursor.execute("""
                    CREATE INDEX IF NOT EXISTS idx_variables_profile_key
                    ON variables(profile_id, key)
                """)

                conn.execute("COMMIT")
                print("Database initialized successfully.")
            except Exception:
                conn.execute("ROLLBACK")
                raise
    except sqlite3.Error as e:
        print(f"Error: Database error - {str(e)}", file=sys.stderr)
        sys.exit(1)


def get_or_create_project(conn: sqlite3.Connection, project_name: str) -> int:
    """Get project ID, creating it if it doesn't exist (idempotent)."""
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM projects WHERE name = ?", (project_name,))
    row = cursor.fetchone()
    if row:
        return row[0]
    cursor.execute("INSERT INTO projects (name) VALUES (?)", (project_name,))
    return cursor.lastrowid


def get_or_create_profile(
    conn: sqlite3.Connection, project_id: int, profile_name: str, parent_id: Optional[int] = None
) -> int:
    """Get profile ID, creating it if it doesn't exist (idempotent)."""
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id FROM profiles WHERE project_id = ? AND name = ?",
        (project_id, profile_name)
    )
    row = cursor.fetchone()
    if row:
        return row[0]
    
    cursor.execute(
        "INSERT INTO profiles (project_id, name, parent_id) VALUES (?, ?, ?)",
        (project_id, profile_name, parent_id)
    )
    return cursor.lastrowid


def set_variable(
    project_name: str, key: str, value: str, profile_name: str = "default", parent_profile: Optional[str] = None
) -> None:
    """Set a variable in the specified project and profile (upsert operation)."""
    # Validate key (basic shell identifier rules)
    if not re.match(r'^[a-zA-Z_][a-zA-Z0-9_]*$', key):
        print(f"Error: Invalid key '{key}'. Keys must be valid shell identifiers (alphanumeric + underscore, cannot start with digit).", file=sys.stderr)
        sys.exit(1)

    try:
        with DBConnection() as conn:
            conn.execute("BEGIN")
            try:
                # Get or create project and profile
                project_id = get_or_create_project(conn, project_name)
                
                # Resolve parent_id if provided
                parent_id = None
                if parent_profile:
                    parent_cursor = conn.cursor()
                    parent_cursor.execute(
                        "SELECT id FROM profiles WHERE project_id = ? AND name = ?",
                        (project_id, parent_profile)
                    )
                    parent_row = parent_cursor.fetchone()
                    if not parent_row:
                        print(f"Error: Parent profile '{parent_profile}' not found in project '{project_name}'", file=sys.stderr)
                        sys.exit(1)
                    parent_id = parent_row[0]

                profile_id = get_or_create_profile(conn, project_id, profile_name, parent_id)
                
                # If parent_id was provided, update the profile's parent (in case it already existed)
                if parent_id is not None:
                     conn.execute(
                        "UPDATE profiles SET parent_id = ? WHERE id = ?",
                        (parent_id, profile_id)
                    )

                # Base64 encode value for basic obfuscation
                encoded_value = base64.b64encode(value.encode('utf-8')).decode('utf-8')

                # Upsert: insert new or update existing variable
                conn.execute("""
                    INSERT INTO variables (profile_id, key, value)
                    VALUES (?, ?, ?)
                    ON CONFLICT(profile_id, key) DO UPDATE SET value = excluded.value
                """, (profile_id, key, encoded_value))

                conn.execute("COMMIT")
                print(f"Set {key} in {project_name}/{profile_name}")
            except Exception:
                conn.execute("ROLLBACK")
                raise
    except sqlite3.IntegrityError as e:
        print(f"Error: Database integrity violation - {str(e)}", file=sys.stderr)
        sys.exit(1)


def get_config(project_name: str, profile_name: str) -> Dict[str, str]:
    """
    Get resolved configuration for a profile using recursive CTE for inheritance.
    
    Algorithm:
    1. Find profile ID by project and profile name
    2. Use recursive CTE to traverse up the parent chain (root -> ... -> target)
    3. Fetch all variables from the hierarchy
    4. Merge variables (child values override parent values)
    
    Returns dictionary with decoded key-value pairs.
    """
    with DBConnection() as conn:
        cursor = conn.cursor()

        # Find target profile ID
        cursor.execute("""
            SELECT p.id FROM profiles p
            JOIN projects pr ON p.project_id = pr.id
            WHERE pr.name = ? AND p.name = ?
        """, (project_name, profile_name))

        profile_row = cursor.fetchone()
        if not profile_row:
            print(f"Error: Profile '{profile_name}' not found in project '{project_name}'", file=sys.stderr)
            sys.exit(1)

        profile_id = profile_row[0]

        # Recursive CTE: traverse from target up to root
        # Depth: 0 = target, 1 = parent, 2 = grandparent, etc.
        cursor.execute("""
            WITH RECURSIVE ancestor_path AS (
                -- Base case: start with target profile
                SELECT id, parent_id, 0 AS depth
                FROM profiles
                WHERE id = ?
                
                UNION ALL
                
                -- Recursive case: traverse up to parent
                SELECT p.id, p.parent_id, ap.depth + 1
                FROM profiles p
                INNER JOIN ancestor_path ap ON p.id = ap.parent_id
            )
            SELECT id FROM ancestor_path
            ORDER BY depth DESC  -- Root first (highest depth), then parents, then target (depth 0)
        """, (profile_id,))

        profile_ids = [row[0] for row in cursor.fetchall()]
        if not profile_ids:
            return {}

        # Fetch all variables from the profile hierarchy
        placeholders = ','.join(['?'] * len(profile_ids))
        cursor.execute(f"""
            SELECT profile_id, key, value
            FROM variables
            WHERE profile_id IN ({placeholders})
        """, profile_ids)

        # Build result: process in order (root -> target) so child values override parent
        profile_order = {pid: idx for idx, pid in enumerate(profile_ids)}
        result: Dict[str, str] = {}
        
        # Sort results in Python to ensure correct override order
        for profile_id, key, encoded_value in sorted(
            cursor.fetchall(), key=lambda x: profile_order[x[0]]
        ):
            result[key] = base64.b64decode(encoded_value.encode('utf-8')).decode('utf-8')

        return result


def use_config(project_name: str, profile_name: str = "default", export: bool = False) -> None:
    """Generate a .env file from the resolved configuration."""
    config = get_config(project_name, profile_name)

    # Write .env file with proper escaping
    with open(".env", "w", encoding="utf-8") as f:
        for key, value in sorted(config.items()):
            # Escape backslashes and quotes for .env format
            escaped_value = value.replace("\\", "\\\\").replace('"', '\\"')
            f.write(f'{key}="{escaped_value}"\n')

    print(f"Generated .env with {len(config)} variables.")


def audit_compare(project_name: str, profile1: str, profile2: str) -> None:
    """Compare two profiles and display differences in a table format."""
    config1 = get_config(project_name, profile1)
    config2 = get_config(project_name, profile2)

    # Find all keys and filter to differences only
    all_keys = set(config1.keys()) | set(config2.keys())
    differences = [
        (key, config1.get(key, "(not set)"), config2.get(key, "(not set)"))
        for key in sorted(all_keys)
        if config1.get(key, "(not set)") != config2.get(key, "(not set)")
    ]

    if not differences:
        print(f"No differences found between {profile1} and {profile2}")
        return

    # Print comparison table
    print(f"\nDifferences between {profile1} and {profile2}:")
    print(f"{'Key':<40} | {profile1:<30} | {profile2}")
    print("-" * 105)

    for key, val1, val2 in differences:
        # Truncate long values for display (30 chars max)
        val1_display = val1[:28] + ".." if len(val1) > 30 else val1
        val2_display = val2[:28] + ".." if len(val2) > 30 else val2
        print(f"{key:<40} | {val1_display:<30} | {val2_display}")


def main() -> None:
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Envy - Environment Variable Manager",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )

    subparsers = parser.add_subparsers(dest="command", help="Command to execute", required=True)

    # Commands
    subparsers.add_parser("init", help="Initialize the database")

    set_parser = subparsers.add_parser("set", help="Set a variable")
    set_parser.add_argument("project", help="Project name")
    set_parser.add_argument("key", help="Variable key")
    set_parser.add_argument("value", help="Variable value")
    set_parser.add_argument("--profile", default="default", help="Profile name (default: default)")
    set_parser.add_argument("--parent", help="Parent profile name (for inheritance)")

    use_parser = subparsers.add_parser("use", help="Generate .env file from profile")
    use_parser.add_argument("project", help="Project name")
    use_parser.add_argument("--profile", default="default", help="Profile name (default: default)")
    use_parser.add_argument("--export", action="store_true", help="Export to .env file")

    audit_parser = subparsers.add_parser("audit", help="Compare two profiles")
    audit_parser.add_argument("project", help="Project name")
    audit_parser.add_argument("--compare", nargs=2, metavar=("PROFILE1", "PROFILE2"),
                             required=True, help="Two profiles to compare")

    args = parser.parse_args()

    try:
        if args.command == "init":
            init_database()
        elif args.command == "set":
            set_variable(args.project, args.key, args.value, args.profile, args.parent)
        elif args.command == "use":
            use_config(args.project, args.profile, args.export)
        elif args.command == "audit":
            audit_compare(args.project, args.compare[0], args.compare[1])
    except sqlite3.IntegrityError as e:
        print(f"Database integrity error: {str(e)}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error: {str(e)}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
