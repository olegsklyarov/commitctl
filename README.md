# Commitment Tracker CLI

Локальный CLI для управления рабочими обязательствами и раннего обнаружения перегруза.

**Цель** — калибровка способности брать реалистичный объём работы, начинать вовремя и завершать до дедлайна.

- Zero configuration
- Single-user, полностью локально
- SQLite, без сетевых зависимостей

## Требования

- Python ≥ 3.12
- [uv](https://github.com/astral-sh/uv) (менеджер пакетов)

## Установка

```bash
git clone <repo>
cd commitctl
uv sync
```

## Использование

```bash
uv run commitctl <command> [arguments]
```

### Команды

| Команда | Описание | Пример |
|---------|----------|--------|
| `take` | Создать commitment | `commitctl take "API streaming endpoint" 3 today` |
| `start` | Начать работу | `commitctl start 1` |
| `done` | Завершить commitment | `commitctl done 1` |
| `list` | Активные commitments | `commitctl list` |
| `today` | Состояние на сегодня | `commitctl today` |
| `expire` | Истечь просроченные | `commitctl expire` |
| `repl` | Интерактивный режим | `commitctl repl` |

### Дедлайны (deadline)

- `today` — конец сегодняшнего дня
- `tomorrow` — конец завтра
- `18:00` — сегодня в 18:00
- `2025-02-28` — указанная дата

### Пример вывода

```
[12] API streaming     3.0h   STARTED
[13] Auth fix          1.0h   PLANNED

Commitments: 3
Started: 1
Remaining hours: 4.5
Risk level: MEDIUM
XP: 13
```

### XP (опыт)

- **Старт ≤ 30 мин** (первый за день): +2 XP
- **Старт** (последующие): +1 XP
- **Завершение вовремя** (факт ≤ 1.3×оценка, до дедлайна): +3 XP
- **Дневной бонус** (accuracy > 0.8): +5 XP

## REPL режим

```bash
uv run commitctl repl
```

Интерактивная сессия с историей и автодополнением. Алиасы:

| Алиас | Команда |
|-------|---------|
| `t` | take |
| `s` | start |
| `d` | done |
| `ls` | list |

```
tracker> t "API" 3 today
tracker> list
tracker> s 1
tracker> done 1
tracker> today
```

## Данные

База SQLite хранится в `~/.commitctl/tracker.db`. Создаётся автоматически при первом запуске.

## Разработка и тестирование

```bash
# Все проверки (isort, ruff, mypy, pytest)
make check

# Только тесты
make pytest

# Автоисправление форматирования и импортов
make fix
make mypy
```

## Структура проекта

```
src/commitctl/
├── main.py              # Точка входа
├── config.py            # DATA_DIR, DB_PATH
├── repl.py              # REPL
├── cli/                 # CLI
├── db/                  # SQLite
├── domain/              # Модели, enums
├── services/            # Бизнес-логика
└── utils/               # time, output
```
