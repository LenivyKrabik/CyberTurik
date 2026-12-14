# Шляхи

Коли робите реалізацію шляху, будь ласка, подумайте, і запишіть сюда, які дані йдуть на вхід/вихід, і подумайте про те чи доречно тут використати querry параметри, і якщо так то і про них напишіть

GET /ping - тест зв'язку з бекендом / роботи бекенду

GET /testdb - тест роботи бд (треба прибрати, тестова шляпа)

## /players

GET /players - всі гравці

GET /players/{nickname} - дані про конкретного гравця

POST /players/new - додати нового гравця
POST /players/{nickname}/retire - закінчити кар'єру гравця
POST /players/{nickname}/joinTeam - додати до команди
POST /players/{nickname}/leaveTeam - прибрати з команди
POST /players/{nickname}/changeTeam - змінити команду гравця
POST /player/{nickname}/promote - підвищити гравця до командира
POST /player/{nickname}/demote - понизити гравця з командира

## /teams

GET /teams - всі команди

GET /teams/{team_name} - інформація про команду

GET /teams/{team_name}/{game_name} - інформація про команду з дисципліни
GET /teams/{team_name}/{game_name}/lastActive - остання активність команди у грі

POST /teams/newteam - додати нову команду
POST /teams/{team_name}/newGame - додати гру команді

## /games

GET /games - всі відслідковувані ігри

- Query: `name` (str, optional), `genre` (GameGenre, optional), `limit` (int, default 20), `offset` (int, default 0)
- Output:

```JSON
{
  "games" : [
    {
      "game_id" : "int",
      "game_genre": "GameGenre"
    }
  ]
}
```

GET /games/teams/{game_id} - всі команди з дисципліни

- Path: `game_id` (int)
- Query: `limit` (int, default 20), `offset` (int, default 0)
- Output:

```JSON
{
  "teams" : [
    {
      "team_id": "int",
      "team_name": "srt",
      "country": "CountryEnum"
    }
  ]
}
```

POST /games/new - додати нову відслідковуєму гру (Вимагає прав адміна)

- Input:

```JSON
{
  "game_name" : "str",
  "game_genre" : "GameGenre"
}
```

- Output:

```JSON
{
  "game_id" : "int",
  "game_name" : "str",
  "game_genre" : "GameGenre"
}
```

## /tournaments

GET /tournaments - всі турніри в базі

GET /tournaments/{tournament_id} - інформація про конкретний турнір
GET /tournaments/{tournament_id}/teams - лише команди учасники

GET /tournaments/active - активні турніри
GET /tournaments/active/{game_name} - активні турніри по грі

GET /tournaments/by-game/{game_id} - турніри за ID гри та статусом

- Path: `game_id` (int)
- Query: `status` (TournamentStatus, default `planned`), `limit` (int, default 20), `offset` (int, default 0)
- Output: список турнірів із назвою гри та організатора

GET /tournaments/search - пошук турнірів за назвою та датою старту

- Query: `q` (str, обов'язковий пошуковий рядок), `date_from` (datetime, опціонально), `limit` (int, default 20), `offset` (int, default 0)
- Output: відсортований список знайдених турнірів з організатором

POST /tournaments/ - створити турнір разом із призовим фондом та спонсорами в одній транзакції

- Input (JSON): `game_id`, `orginizer_id`, `tournament_name`, `start_date`, `status`, масив `prizes` (`place`, `prize`), масив `sponsors` (`sponsor_name`, `budget`)
- Output: створений турнір із підвантаженими списками `prizes` та `sponsors` (201 Created)

PATCH /tournaments/{tournament_id}/start - запустити турнір (зміна статусу на `happening` з блокуванням `FOR UPDATE` та перевіркою наявності >= 2 команд і >= 1 призу)

- Path: `tournament_id` (int)
- Output: `{"tournament_id": int, "status": "happening"}`

DELETE /tournaments/{tournament_id} - жорстке видалення скасованого (`cancelled`) турніру без зіграних матчів із каскадним очищенням призів, спонсорів та заявок

- Path: `tournament_id` (int)
- Output: `{"deleted_tournament_id": int}`

POST /tournaments/new - новйи турнір
POST /tournaments/{tournament_id}/newMatch - новий матч між командами
POST /tournaments/{tournament_id}/end - завершити турнір та визначити місця
POST /tournaments/{tournament_id}/status - змінити статут турніру
POST /tournaments/{tournament_id}/newSponsor - додати спонсора

## /matches

POST /matches/{match_id}/winer - визначити переможця матчу

## /orginizers

GET /orginizers - всі організатори

GET /orginizers/{orginizer_name} - інформація про організатора
GET /orginizers/{orginizer_name}/last_active - остання активність організатора

POST /orginizers/new - новий організатор
POST /orginizers/newAndTournament - новий організатор і турнір

## /sponsors

DELETE /sponsors/{sponsor_id} - видалити спонсора
PATCH /sponsors/{sponsor_id}/budget - оновити бюджет спонсора


## /analitics

GET /tournaments/analytics/financial - фінансовий рейтинг ігор за обсягом спонсорських бюджетів, кількістю команд-учасниць та часткою ринку (CTE + віконні функції `DENSE_RANK`, `SUM() OVER()`) (Реалізовано: Драшпуль Олександр)

- Input: без параметрів
- Output: список ігор із полями `game_id`, `game_name`, `game_genre`, `tournaments_count`, `total_participating_teams`, `total_sponsor_budget`, `avg_sponsorship_size`, `budget_rank`, `market_share_percent`
