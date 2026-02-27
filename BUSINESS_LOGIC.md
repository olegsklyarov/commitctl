# Business Logic

Документация бизнес-логики Commitment Tracker без привязки к UI/CLI.

---

## 1. Core Concepts

### Commitment

Обещание завершить измеримый результат к дедлайну.

**Обязательные поля:**
- `id` — уникальный идентификатор
- `title` — название
- `deliverable` — измеримый результат (по умолчанию = title)
- `estimate_hours` — оценка в часах
- `deadline` — дедлайн (datetime)
- `taken_at` — момент принятия обязательства
- `status` — текущий статус
- `type` — work | strategic

**Опциональные (заполняются по ходу lifecycle):**
- `started_at` — момент начала работы
- `completed_at` — момент завершения

### Status

| Status    | Описание                                  |
|-----------|-------------------------------------------|
| `planned` | Создано, работа не начата                 |
| `started` | Работа начата                             |
| `done`    | Завершено до дедлайна                     |
| `expired` | Просрочено (deadline прошёл, статус planned/started) |

---

## 2. Lifecycle

### Допустимые переходы

| From     | To       |
|----------|----------|
| planned  | started  |
| planned  | expired  |
| started  | done     |
| started  | expired  |

### Валидация

- **Start**: допустим только при status = planned
- **Done**: допустим только при status = started
- Повторный start или done без старта → ошибка

---

## 3. Time & Deadline

**Reference date** — дата, от которой считаются «сегодня», «завтра» и т.п.

**Парсинг deadline (относительно reference):**
- `today` → конец текущего дня (23:59:59)
- `tomorrow` → конец следующего дня
- `HH:MM` / `HH:MM:SS` → тот же день, указанное время
- `YYYY-MM-DD` → конец указанного дня

**«Сегодня»** для commitment — дата, на которую попадает `deadline`.

---

## 4. Risk Engine

**Вход:** сумма `estimate_hours` по commitments со статусом planned или started и deadline «сегодня».

**Формула:** `risk_ratio = remaining_hours / available_work_hours`  
По умолчанию `available_work_hours = 8`.

**Уровни риска:**

| risk_ratio | Level  |
|-------------|--------|
| < 0.6       | LOW    |
| 0.6 – 1.0   | MEDIUM |
| > 1.0       | HIGH   |

**Активные часы** — только commitments с deadline сегодня и status in (planned, started). DONE и EXPIRED не учитываются.

---

## 5. XP Engine

### Начисление при Start

| Условие                             | XP |
|------------------------------------|----|
| Первый start за день, latency ≤ 30 мин | 2 |
| Остальные starts за день           | 1 |

**Latency** = `started_at - taken_at` в минутах.  
**Первый start за день** — нет других commitments с `started_at` в тот же день и раньше.

### Начисление при Done

| Условие                                | XP |
|----------------------------------------|----|
| On-time completion                     | 3  |
| Overrun или после deadline             | 0  |

**On-time:**
- `completed_at ≤ deadline`
- `actual_hours ≤ estimate_hours × 1.3`  
  где `actual_hours = (completed_at - started_at)` в часах

### Daily Bonus

**Условие:** accuracy > 0.8 и бонус ещё не начислялся за этот день.

**Accuracy** = `on_time_count / done_count` по commitments с deadline «сегодня» и status done.

**On-time** для accuracy — те же правила, что и для XP при done.

**XP:** +5 (один раз в день).

---

## 6. Expire

**Expire** — переход planned/started → expired, если `deadline < now`.

Выполняется явно (отдельная операция), не в фоне.

---

## 7. Queries

### Active commitments

Commitments с `status ≠ expired`.

### Today's pending

Commitments с `deadline` «сегодня» и `status in (planned, started)`.

### Today's done

Commitments с `deadline` «сегодня» и `status = done`.

---

## 8. Example Cases

### Case 1: Sequential On-Time Day

**Input sequence (2026-02-27):**

1. **08:55** — take 3 commitments: 3h, 1h, 1h, deadline today
2. **09:10** — start #1 (latency 15 min)
3. **11:40** — done #1 (2.5h actual, 3h estimate, 2.5 ≤ 3.9 ✓)
4. **11:45** — start #2
5. **12:45** — done #2 (1h actual, 1h estimate ✓)
6. **15:00** — start #3
7. **16:00** — done #3 (1h actual, 1h estimate ✓)
8. **16:00** — award daily bonus (accuracy 3/3 = 1.0 > 0.8)

**Expected:**

- All 3: status = done, none expired
- XP: 2 (first start) + 3 + 1 + 3 + 1 + 3 (done) + 5 (daily) = **18**
- Risk at 08:55: 5h / 8h = 0.625 → MEDIUM

---

### Case 2: Late Start — No First Bonus (2 XP)

**Input:**

- **09:00** — take commitment 2h, today
- **10:00** — start (latency 60 min > 30)

**Expected:**

- Start XP = 1 (first AND latency ≤ 30 мин → 2 XP; иначе → 1 XP)

_Уточнение:_ first start + latency > 30 → 1 XP.

---

### Case 3: Overrun, No Done XP

**Input:**

- take 2h, today
- start
- done через 3h (3 > 2×1.3 = 2.6)

**Expected:**

- Done XP = 0
- Accuracy для этого commitment = 0

---

### Case 4: Missed Deadline, No Done XP

**Input:**

- take 1h, deadline today 23:59
- start
- done на следующий день 00:10

**Expected:**

- Done XP = 0 (completed_at > deadline)
- Accuracy = 0 для этого commitment

---

### Case 5: Expire Only Overdue

**Input (now = 2026-02-28 10:00):**

- Commitment A: deadline 2026-02-27 23:59, status planned
- Commitment B: deadline 2026-02-28 18:00, status planned

**After expire:**

- A → expired
- B → planned (deadline ещё не прошёл)

---

### Case 6: Daily Bonus Once Per Day

**Input:**

- День 1: 4/4 done on-time, accuracy = 1.0 → +5 XP
- Повторный запрос daily bonus в тот же день

**Expected:**

- Первый вызов: +5 XP
- Второй вызов: +0 XP (уже начислено за день)

---

### Case 7: Low Risk Day

**Input:**

- 2 commitments по 1h, deadline today, status planned
- remaining_hours = 2
- available = 8

**Expected:**

- risk_ratio = 2/8 = 0.25 → **LOW**

---

### Case 8: High Risk Overcommit

**Input:**

- 3 commitments: 4h, 4h, 2h, deadline today, planned/started
- remaining_hours = 10

**Expected:**

- risk_ratio = 10/8 = 1.25 → **HIGH**
