# Envy - Environment Variable Manager

**Git for Environment Variables** | A production-grade CLI tool for managing environment variables using SQLite with hierarchical profile inheritance

![Python 3](https://img.shields.io/badge/Python-3.7+-blue.svg)
![SQLite](https://img.shields.io/badge/SQLite-3-green.svg)
![No Pip](https://img.shields.io/badge/No%20Pip-Required-lightgrey.svg)

---

## 🚀 Key Features

- **Single file architecture** — Everything in one `envy.py` file
- **Local SQLite database** — No external dependencies, no cloud sync needed
- **Hierarchical profiles** — Profiles can inherit from parent profiles with recursive resolution
- **Project-based organization** — Multiple projects with isolated profiles and variables
- **Base64 encoding** — Values are encoded to prevent casual inspection
- **Zero dependencies** — Uses only Python standard library (`sqlite3`, `argparse`, `base64`, `typing`)
- **Production-ready** — Foreign key constraints, explicit transactions, error handling

---

## 📦 Quick Start

### Download

Download the `envy.py` file to your project directory:

```bash
curl -O https://example.com/envy.py
# or
wget https://example.com/envy.py
```

### Make Executable (Optional)

```bash
chmod +x envy.py
```

Now you can run it as `./envy.py` or `python3 envy.py`.

---

## 📝 Usage Guide

### Initialize Database

Initialize the SQLite database with the required schema:

```bash
python3 envy.py init
```

This creates `envy.db` in the current directory with tables for projects, profiles, and variables.

---

### Set Variable

Set or update an environment variable in a project and profile:

```bash
python3 envy.py set myproject DATABASE_URL "postgresql://localhost/mydb" --profile production
```

**Command format:**
```bash
python3 envy.py set <project> <key> <value> [--profile <name>]
```

**Arguments:**
- `<project>` — Project name (creates if doesn't exist)
- `<key>` — Environment variable key
- `<value>` — Environment variable value (use quotes for spaces/special chars)
- `--profile` — Profile name (optional, defaults to "default")

**Examples:**

```bash
# Set variable in default profile
python3 envy.py set myapp API_KEY "secret123"

# Set variable in specific profile
python3 envy.py set myapp API_KEY "prod-secret" --profile production

# Update existing variable (upsert operation)
python3 envy.py set myapp DATABASE_URL "postgresql://new-host/db" --profile staging
```

---

### Generate .env File

Generate a `.env` file from a project profile with resolved inheritance:

```bash
python3 envy.py use myproject --profile production
```

**Command format:**
```bash
python3 envy.py use <project> [--profile <name>] [--export]
```

**Arguments:**
- `<project>` — Project name
- `--profile` — Profile name (optional, defaults to "default")
- `--export` — Export flag (currently always exports to .env)

**Examples:**

```bash
# Generate .env from default profile
python3 envy.py use myapp

# Generate .env from specific profile
python3 envy.py use myapp --profile production

# The command generates .env file with all resolved variables
# Output: "Generated .env with X variables."
```

**Output format (`.env` file):**
```bash
API_KEY="secret123"
DATABASE_URL="postgresql://localhost/mydb"
REDIS_URL="redis://localhost:6379"
```

---

### Compare Profiles (Audit)

Compare two profiles to see differences:

```bash
python3 envy.py audit myproject --compare production staging
```

**Command format:**
```bash
python3 envy.py audit <project> --compare <profile1> <profile2>
```

**Arguments:**
- `<project>` — Project name
- `--compare` — Two profile names to compare (required)

**Output format:**
```
Differences between production and staging:
Key                                     | production                     | staging
---------------------------------------------------------------------------------------------------------
API_KEY                                 | prod-secret-123                | staging-secret-456
DATABASE_URL                            | postgresql://prod/db           | postgresql://staging/db
```

If no differences found:
```
No differences found between production and staging
```

---

## 🔄 Workflow Example

Complete workflow from initialization to profile management:

```bash
# 1. Initialize database
python3 envy.py init

# 2. Set variables in base profile
python3 envy.py set myapp DATABASE_URL "postgresql://localhost/mydb" --profile base
python3 envy.py set myapp REDIS_URL "redis://localhost:6379" --profile base

# 3. Set variables in production profile (inherits from base)
python3 envy.py set myapp DATABASE_URL "postgresql://prod-server/mydb" --profile production
python3 envy.py set myapp API_KEY "prod-secret-key" --profile production

# 4. Set variables in staging profile (inherits from base)
python3 envy.py set myapp DATABASE_URL "postgresql://staging-server/mydb" --profile staging
python3 envy.py set myapp API_KEY "staging-secret-key" --profile staging

# 5. Generate .env file for production
python3 envy.py use myapp --profile production
# Creates .env with: DATABASE_URL (from production), REDIS_URL (inherited from base), API_KEY (from production)

# 6. Compare profiles
python3 envy.py audit myapp --compare production staging
# Shows differences between production and staging

# 7. Use the .env file in your application
source .env  # or use with docker-compose, etc.
```

---

## 🏗️ Architecture

### Hierarchical Profile Inheritance

Envy supports **hierarchical profile inheritance**:

- **Projects** — Top-level containers
- **Profiles** — Configuration sets within a project (can have parent profiles)
- **Variables** — Key-value pairs stored per profile

**Inheritance behavior:**
- Child profiles inherit all variables from parent profiles
- Child values override parent values for the same key
- Resolution uses recursive SQL CTE to traverse the hierarchy
- Variables are merged in order: root → parent → child (child overrides)

**Example hierarchy:**
```
Project: myapp
  ├─ Profile: base
  │   ├─ DATABASE_URL="postgresql://localhost/mydb"
  │   └─ REDIS_URL="redis://localhost:6379"
  │
  ├─ Profile: production (parent: base)
  │   ├─ DATABASE_URL="postgresql://prod-server/mydb"  (overrides base)
  │   └─ API_KEY="prod-secret-key"  (new variable)
  │
  └─ Profile: staging (parent: base)
      ├─ DATABASE_URL="postgresql://staging-server/mydb"  (overrides base)
      └─ API_KEY="staging-secret-key"  (new variable)
```

When resolving `production` profile:
- `DATABASE_URL` comes from `production` (overrides base)
- `REDIS_URL` comes from `base` (inherited)
- `API_KEY` comes from `production` (new)

---

## 📋 Command Reference

| Command | Description | Example |
|---------|-------------|---------|
| `init` | Initialize the database | `python3 envy.py init` |
| `set <proj> <key> <val> [--profile <name>]` | Set/update variable | `python3 envy.py set myapp API_KEY "secret" --profile prod` |
| `use <proj> [--profile <name>]` | Generate .env file | `python3 envy.py use myapp --profile production` |
| `audit <proj> --compare <p1> <p2>` | Compare two profiles | `python3 envy.py audit myapp --compare prod staging` |

---

## 🔒 Security Features

- **Foreign key constraints** — Enabled on all database connections
- **Explicit transactions** — All write operations use BEGIN/COMMIT/ROLLBACK
- **Base64 encoding** — Variable values are encoded to prevent casual inspection
- **Data integrity** — SQLite foreign keys ensure referential integrity

---

## 🛠️ Technical Details

- **Database**: SQLite (`envy.db`)
- **Python Version**: 3.7+
- **Dependencies**: None (standard library only)
  - `sqlite3` — Database operations
  - `argparse` — CLI parsing
  - `base64` — Value encoding
  - `typing` — Type hints
- **Storage**: Local only, no cloud sync
- **File Size**: ~10-15 KB (single file)
- **Schema**: 
  - `projects` — Project definitions
  - `profiles` — Profile definitions (with parent_id for hierarchy)
  - `variables` — Key-value pairs (base64 encoded)

---

## 📄 License

MIT License — feel free to use, modify, and distribute.

---

## 🤝 Contributing

Contributions welcome! Please open an issue or submit a pull request.
