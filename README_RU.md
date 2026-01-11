# Envy - Менеджер переменных окружения

**Git для переменных окружения** | Профессиональная CLI-утилита для управления переменными окружения через SQLite с иерархическим наследованием профилей

![Python 3](https://img.shields.io/badge/Python-3.7+-blue.svg)
![SQLite](https://img.shields.io/badge/SQLite-3-green.svg)
![No Pip](https://img.shields.io/badge/No%20Pip-Required-lightgrey.svg)

---

## 🚀 Ключевые возможности

- **Однофайловая архитектура** — Всё в одном файле `envy.py`
- **Локальная база SQLite** — Без внешних зависимостей, без облачной синхронизации
- **Иерархические профили** — Профили могут наследоваться от родительских с рекурсивным разрешением
- **Организация по проектам** — Множество проектов с изолированными профилями и переменными
- **Кодирование Base64** — Значения кодируются для защиты от случайного просмотра
- **Нулевые зависимости** — Используется только стандартная библиотека Python (`sqlite3`, `argparse`, `base64`, `typing`)
- **Готовность к продакшену** — Ограничения внешних ключей, явные транзакции, обработка ошибок

---

## 📦 Быстрый старт

### Загрузка

Скачайте файл `envy.py` в директорию вашего проекта:

```bash
curl -O https://example.com/envy.py
# или
wget https://example.com/envy.py
```

### Сделать исполняемым (опционально)

```bash
chmod +x envy.py
```

Теперь вы можете запускать его как `./envy.py` или `python3 envy.py`.

---

## 📝 Руководство по использованию

### Инициализация базы данных

Инициализируйте базу данных SQLite с необходимой схемой:

```bash
python3 envy.py init
```

Это создаст `envy.db` в текущей директории с таблицами для проектов, профилей и переменных.

---

### Установка переменной

Установите или обновите переменную окружения в проекте и профиле:

```bash
python3 envy.py set myproject DATABASE_URL "postgresql://localhost/mydb" --profile production
```

**Формат команды:**
```bash
python3 envy.py set <проект> <ключ> <значение> [--profile <имя>]
```

**Аргументы:**
- `<проект>` — Имя проекта (создаётся, если не существует)
- `<ключ>` — Ключ переменной окружения
- `<значение>` — Значение переменной окружения (используйте кавычки для пробелов/спецсимволов)
- `--profile` — Имя профиля (опционально, по умолчанию "default")

**Примеры:**

```bash
# Установить переменную в профиле по умолчанию
python3 envy.py set myapp API_KEY "secret123"

# Установить переменную в конкретном профиле
python3 envy.py set myapp API_KEY "prod-secret" --profile production

# Обновить существующую переменную (операция upsert)
python3 envy.py set myapp DATABASE_URL "postgresql://new-host/db" --profile staging
```

---

### Генерация .env файла

Сгенерируйте файл `.env` из профиля проекта с разрешённым наследованием:

```bash
python3 envy.py use myproject --profile production
```

**Формат команды:**
```bash
python3 envy.py use <проект> [--profile <имя>] [--export]
```

**Аргументы:**
- `<проект>` — Имя проекта
- `--profile` — Имя профиля (опционально, по умолчанию "default")
- `--export` — Флаг экспорта (в настоящее время всегда экспортирует в .env)

**Примеры:**

```bash
# Сгенерировать .env из профиля по умолчанию
python3 envy.py use myapp

# Сгенерировать .env из конкретного профиля
python3 envy.py use myapp --profile production

# Команда генерирует .env файл со всеми разрешёнными переменными
# Вывод: "Generated .env with X variables."
```

**Формат вывода (файл `.env`):**
```bash
API_KEY="secret123"
DATABASE_URL="postgresql://localhost/mydb"
REDIS_URL="redis://localhost:6379"
```

---

### Сравнение профилей (Audit)

Сравните два профиля, чтобы увидеть различия:

```bash
python3 envy.py audit myproject --compare production staging
```

**Формат команды:**
```bash
python3 envy.py audit <проект> --compare <профиль1> <профиль2>
```

**Аргументы:**
- `<проект>` — Имя проекта
- `--compare` — Два имени профилей для сравнения (обязательно)

**Формат вывода:**
```
Differences between production and staging:
Key                                     | production                     | staging
---------------------------------------------------------------------------------------------------------
API_KEY                                 | prod-secret-123                | staging-secret-456
DATABASE_URL                            | postgresql://prod/db           | postgresql://staging/db
```

Если различий не найдено:
```
No differences found between production and staging
```

---

## 🔄 Пример workflow

Полный workflow от инициализации до управления профилями:

```bash
# 1. Инициализация базы данных
python3 envy.py init

# 2. Установка переменных в базовом профиле
python3 envy.py set myapp DATABASE_URL "postgresql://localhost/mydb" --profile base
python3 envy.py set myapp REDIS_URL "redis://localhost:6379" --profile base

# 3. Установка переменных в профиле production (наследуется от base)
python3 envy.py set myapp DATABASE_URL "postgresql://prod-server/mydb" --profile production
python3 envy.py set myapp API_KEY "prod-secret-key" --profile production

# 4. Установка переменных в профиле staging (наследуется от base)
python3 envy.py set myapp DATABASE_URL "postgresql://staging-server/mydb" --profile staging
python3 envy.py set myapp API_KEY "staging-secret-key" --profile staging

# 5. Генерация .env файла для production
python3 envy.py use myapp --profile production
# Создаёт .env с: DATABASE_URL (из production), REDIS_URL (унаследован от base), API_KEY (из production)

# 6. Сравнение профилей
python3 envy.py audit myapp --compare production staging
# Показывает различия между production и staging

# 7. Использование .env файла в вашем приложении
source .env  # или используйте с docker-compose и т.д.
```

---

## 🏗️ Архитектура

### Иерархическое наследование профилей

Envy поддерживает **иерархическое наследование профилей**:

- **Проекты** — Контейнеры верхнего уровня
- **Профили** — Наборы конфигураций в рамках проекта (могут иметь родительские профили)
- **Переменные** — Пары ключ-значение, хранящиеся на профиль

**Поведение наследования:**
- Дочерние профили наследуют все переменные от родительских профилей
- Значения дочерних переопределяют значения родительских для того же ключа
- Разрешение использует рекурсивный SQL CTE для обхода иерархии
- Переменные объединяются в порядке: корень → родитель → дочерний (дочерний переопределяет)

**Пример иерархии:**
```
Проект: myapp
  ├─ Профиль: base
  │   ├─ DATABASE_URL="postgresql://localhost/mydb"
  │   └─ REDIS_URL="redis://localhost:6379"
  │
  ├─ Профиль: production (родитель: base)
  │   ├─ DATABASE_URL="postgresql://prod-server/mydb"  (переопределяет base)
  │   └─ API_KEY="prod-secret-key"  (новая переменная)
  │
  └─ Профиль: staging (родитель: base)
      ├─ DATABASE_URL="postgresql://staging-server/mydb"  (переопределяет base)
      └─ API_KEY="staging-secret-key"  (новая переменная)
```

При разрешении профиля `production`:
- `DATABASE_URL` берётся из `production` (переопределяет base)
- `REDIS_URL` берётся из `base` (унаследован)
- `API_KEY` берётся из `production` (новый)

---

## 📋 Справочник команд

| Команда | Описание | Пример |
|---------|----------|--------|
| `init` | Инициализация базы данных | `python3 envy.py init` |
| `set <проект> <ключ> <значение> [--profile <имя>]` | Установить/обновить переменную | `python3 envy.py set myapp API_KEY "secret" --profile prod` |
| `use <проект> [--profile <имя>]` | Сгенерировать .env файл | `python3 envy.py use myapp --profile production` |
| `audit <проект> --compare <п1> <п2>` | Сравнить два профиля | `python3 envy.py audit myapp --compare prod staging` |

---

## 🔒 Функции безопасности

- **Ограничения внешних ключей** — Включены на всех подключениях к базе данных
- **Явные транзакции** — Все операции записи используют BEGIN/COMMIT/ROLLBACK
- **Кодирование Base64** — Значения переменных кодируются для защиты от случайного просмотра
- **Целостность данных** — Внешние ключи SQLite обеспечивают ссылочную целостность

---

## 🛠️ Технические детали

- **База данных**: SQLite (`envy.db`)
- **Версия Python**: 3.7+
- **Зависимости**: Отсутствуют (только стандартная библиотека)
  - `sqlite3` — Операции с базой данных
  - `argparse` — Парсинг CLI
  - `base64` — Кодирование значений
  - `typing` — Аннотации типов
- **Хранилище**: Только локальное, без облачной синхронизации
- **Размер файла**: ~10-15 КБ (один файл)
- **Схема**: 
  - `projects` — Определения проектов
  - `profiles` — Определения профилей (с parent_id для иерархии)
  - `variables` — Пары ключ-значение (кодируются в base64)

---

## 📄 Лицензия

MIT License — используйте, изменяйте и распространяйте свободно.

---

## 🤝 Участие в разработке

Вклад приветствуется! Пожалуйста, создайте issue или отправьте pull request.
