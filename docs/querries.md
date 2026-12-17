# Аналітичні SQL-запити

### Запит 1: Фінансовий рейтинг ігор та частка ринку спонсорських бюджетів

**Бізнес-питання:**
Які кіберспортивні дисципліни залучають найбільший обсяг спонсорських інвестицій на активних і завершених турнірах, яка середня сума спонсорського контракту, скільки команд бере участь та яку відсоткову частку загального бюджету займає кожна гра?

**SQL-запит:**

```sql
WITH game_financials AS (
    SELECT
        g.game_id,
        g.game_name,
        g.game_genre::text AS game_genre,
        COUNT(DISTINCT t.tournament_id) AS tournaments_count,
        COUNT(DISTINCT tp.game_team_id) AS total_participating_teams,
        COALESCE(SUM(s.budget), 0) AS total_sponsor_budget,
        ROUND(COALESCE(AVG(s.budget), 0), 2) AS avg_sponsorship_size
    FROM game g
    JOIN tournament t ON g.game_id = t.game_id
    LEFT JOIN sponsor s ON t.tournament_id = s.tournament_id
    LEFT JOIN tournament_participation tp ON t.tournament_id = tp.tournament_id
    WHERE t.status IN ('happening', 'done')
    GROUP BY g.game_id, g.game_name, g.game_genre
    HAVING COUNT(DISTINCT t.tournament_id) >= 1
)
SELECT
    game_id,
    game_name,
    game_genre,
    tournaments_count,
    total_participating_teams,
    total_sponsor_budget,
    avg_sponsorship_size,
    DENSE_RANK() OVER (ORDER BY total_sponsor_budget DESC) AS budget_rank,
    ROUND(
        total_sponsor_budget * 100.0 / NULLIF(SUM(total_sponsor_budget) OVER (), 0),
        2
    ) AS market_share_percent
FROM game_financials
ORDER BY budget_rank ASC, total_participating_teams DESC;
```

### Запит 2: Остання активність команди у грі

**Бізнес-питання:**
Яка дата останнього матчу конкретної команди у конкретній грі?

**SQL-запит:**

```sql
SELECT
    game_team.game_team_id,
    team.team_id,
    team.team_name,
    game.game_id,
    game.game_name,
    MAX(game_match.match_date) AS last_active
FROM game_team
JOIN team ON team.team_id = game_team.team_id
JOIN game ON game.game_id = game_team.game_id
LEFT OUTER JOIN match_participant ON match_participant.game_team_id = game_team.game_team_id
LEFT OUTER JOIN game_match ON game_match.game_match_id = match_participant.game_match_id
WHERE game_team.team_id = :team_id AND game_team.game_id = :game_id
GROUP BY game_team.game_team_id, team.team_id, team.team_name, game.game_id, game.game_name;
```

Пояснення:

- JOIN таблиць `game_team`, `team`, `game`, `match_participant` та `game_match` (4 JOIN-и)
- Агрегатна функція `MAX(game_match.match_date)` для визначення дати останнього матчу
- Групування за ідентифікаторами та назвами команди й гри
- Фільтрація за `team_id` та `game_id`

Приклад виводу:
| game_id | game_name | team_id | team_name | last_active |
|---------|-----------|---------|-----------|-------------|
| 1 | Counter-Strike 2 | 2 | NAVI | 2026-03-15 |

### Запит 3: Активність в іграх

**Бізнес-питання:**
Які з ігор є найбільш активними по метриці кількості проведених матчів за останній рік?

**SQL-запит:**

```sql
SELECT
	DENSE_RANK() OVER (ORDER BY COUNT(gm.game_match_id) desc) as rank,
	g.game_name,
	COUNT(gm.game_match_id) as match_count
FROM game g
JOIN tournament t USING (game_id)
JOIN game_match gm USING (tournament_id)
WHERE t.status <> 'cancelled'
	AND gm.status <> 'cancelled'
	AND CURRENT_DATE <= t.start_date + INTERVAL '1 year'
GROUP BY g.game_name, g.game_id
ORDER BY rank asc, game_name asc

```

Пояснення:

- Вибір з таблиці game та JOIN'и з tournament та game_match
- Групування по грі (поля game_id для групування та game_name, бо воно показується в фінальній відповіді)
- Функція агрегації - COUNT(), рахує кільіксть матчів для кожної гри
- Обмеження по даті провдедення не пізніше ніж останній рік. Також вріховує заплановані турніри.
- Віконна функція DENSE_RANK() щоб стоврити рейтинг ігор. Dense бо в цьому випадку немає причин чому треба було б пропускати місця.

Приклад виводу:
| rank | game_name | match_count |
|------|-----------|-------------|
| 1 | Counter-Strike 2 | 10 |
| 2 | Valorant | 7 |
| 3 | Chess | 5 |

### Запит 4: Аналітика спонсорських бюджетів організаторів

**Бізнес-питання:**

Які організатори кіберспортивних турнірів залучають найбільше спонсорських коштів, скільки спонсорів вони мають, а також який загальний та середній бюджет їхніх спонсорських контрактів?

**SQL-запит:**

```sql
SELECT
    o.orginizer_id,
    o.orginizer_name,
    COUNT(s.sponsor_id) AS sponsor_count,
    SUM(s.budget) AS total_budget,
    AVG(s.budget) AS average_budget
FROM orginizer o
JOIN tournament t ON o.orginizer_id = t.orginizer_id
JOIN sponsor s ON t.tournament_id = s.tournament_id
GROUP BY
    o.orginizer_id,
    o.orginizer_name
HAVING COUNT(s.sponsor_id) >= 2
ORDER BY total_budget DESC;
```

**Пояснення:**

- Вибір даних із таблиць `orginizer`, `tournament` та `sponsor`.
- Використання двох `JOIN` для зв'язку організаторів із турнірами та їхніми спонсорами.
- Функція `COUNT()` визначає кількість спонсорів кожного організатора.
- Функція `SUM()` обчислює загальний бюджет усіх спонсорських контрактів організатора.
- Функція `AVG()` визначає середній бюджет одного спонсорського контракту.
- Групування за `orginizer_id` та `orginizer_name` дозволяє отримати окрему статистику для кожного організатора.
- Умова `HAVING COUNT(s.sponsor_id) >= 2` залишає лише організаторів, які мають щонайменше двох спонсорів.
- Сортування `ORDER BY total_budget DESC` формує рейтинг організаторів за загальним спонсорським бюджетом у порядку спадання.

**Приклад виводу:**

| orginizer_id | orginizer_name | sponsor_count | total_budget | average_budget |
|--------------|----------------|--------------:|-------------:|---------------:|
| 1 | Organizer A | 2 | 750000.00 | 375000.00 |
| 2 | Organizer B | 3 | 650000.00 | 216666.67 |