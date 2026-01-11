# PVC - Prompt Version Control

**Git for Prompts** | A minimalistic CLI tool for local version control of text prompts

![Python 3](https://img.shields.io/badge/Python-3.7+-blue.svg)
![SQLite](https://img.shields.io/badge/SQLite-3-green.svg)
![No Pip](https://img.shields.io/badge/No%20Pip-Required-lightgrey.svg)

---

## 🚀 Key Features

- **Single file architecture** — Everything in one `pvc.py` file
- **Local SQLite database** — No external dependencies, no cloud sync needed
- **Git-like workflow** — Familiar commands: `add`, `commit`, `log`, `get`, `list`
- **Zero dependencies** — Uses only Python standard library (`sqlite3`, `argparse`, `datetime`)
- **Lightweight & Fast** — Minimal overhead, instant operations

---

## 📦 Quick Start

### Download

Download the `pvc.py` file to your project directory:

```bash
curl -O https://example.com/pvc.py
# or
wget https://example.com/pvc.py
```

### Make Executable (Optional)

```bash
chmod +x pvc.py
```

Now you can run it as `./pvc.py` or `python3 pvc.py`.

---

## 📝 Usage Guide

### Initialize Repository

Initialize a new PVC repository in the current directory:

```bash
python3 pvc.py init
```

This creates a `.pvc/` directory with a SQLite database.

---

### Add / Update Prompt

Add a new prompt or update an existing one with a version message:

```bash
python3 pvc.py add my-prompt "You are a helpful assistant. Please answer questions concisely." -m "v1"
```

**Command format:**
```bash
python3 pvc.py add <prompt-name> "<prompt-text>" -m "<message>"
```

**Arguments:**
- `<prompt-name>` — Unique identifier for your prompt
- `<prompt-text>` — The actual prompt text (use quotes for multi-word prompts)
- `-m, --message` — Version message/description (optional, defaults to timestamp)

**Examples:**

```bash
# Simple addition
python3 pvc.py add greeting "Hello, how can I help you?"

# With custom message
python3 pvc.py add system-prompt "You are an expert Python developer." -m "Initial version"

# Update existing prompt
python3 pvc.py add greeting "Hello! Welcome to our service. How may I assist you today?" -m "More friendly version"
```

---

### View History (Log)

See the version history for a specific prompt:

```bash
python3 pvc.py log my-prompt
```

**Output format:**
```
Version  | Date                | Message
---------|---------------------|------------------
3        | 2024-01-15 14:30:00 | More friendly version
2        | 2024-01-15 10:20:00 | Added emojis
1        | 2024-01-14 16:45:00 | Initial version
```

View all prompts and their latest versions:

```bash
python3 pvc.py log
```

---

### Get Prompt Text

Retrieve a specific version of a prompt:

```bash
# Get latest version
python3 pvc.py get my-prompt

# Get specific version
python3 pvc.py get my-prompt -v 2
```

**Command format:**
```bash
python3 pvc.py get <prompt-name> [-v <version-number>]
```

**Examples:**

```bash
# Latest version
python3 pvc.py get greeting

# Specific version
python3 pvc.py get greeting -v 1
```

---

### List All Prompts

Show all prompts with their latest version info:

```bash
python3 pvc.py list
```

**Output:**
```
Prompt Name      | Latest Version | Last Updated        | Latest Message
-----------------|----------------|---------------------|------------------
greeting         | 3              | 2024-01-15 14:30:00 | More friendly version
system-prompt    | 1              | 2024-01-14 16:45:00 | Initial version
my-prompt        | 2              | 2024-01-15 10:20:00 | Added features
```

---

## 🔄 Workflow Example

Complete workflow from initialization to version management:

```bash
# 1. Initialize repository
python3 pvc.py init

# 2. Add your first prompt
python3 pvc.py add greeting "Hello!" -m "Initial greeting"

# 3. Check what you have
python3 pvc.py list

# 4. Update the prompt
python3 pvc.py add greeting "Hello! How can I help you today?" -m "More detailed greeting"

# 5. View version history
python3 pvc.py log greeting

# 6. Get a specific version (e.g., rollback to version 1)
python3 pvc.py get greeting -v 1

# 7. Use the prompt in your script
GREETING=$(python3 pvc.py get greeting)
echo "$GREETING"

# 8. Check all prompts
python3 pvc.py list
```

---

## 📋 Command Reference

| Command | Description | Example |
|---------|-------------|---------|
| `init` | Initialize PVC repository | `python3 pvc.py init` |
| `add <name> <text> [-m <msg>]` | Add/update prompt with version | `python3 pvc.py add prompt "text" -m "v1"` |
| `log [<name>]` | Show version history | `python3 pvc.py log greeting` |
| `get <name> [-v <version>]` | Get prompt text (latest or specific version) | `python3 pvc.py get greeting -v 1` |
| `list` | List all prompts with latest info | `python3 pvc.py list` |

---

## 🛠️ Technical Details

- **Database**: SQLite (`.pvc/pvc.db`)
- **Python Version**: 3.7+
- **Dependencies**: None (standard library only)
- **Storage**: Local only, no cloud sync
- **File Size**: ~10-20 KB (single file)

---

## 📄 License

MIT License — feel free to use, modify, and distribute.

---

## 🤝 Contributing

Contributions welcome! Please open an issue or submit a pull request.
