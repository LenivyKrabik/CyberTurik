# Аналітичні SQL-запити

### Запит 1: Фінансовий рейтинг ігор та частка ринку спонсорських бюджетів (Драшпуль Олександр)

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
