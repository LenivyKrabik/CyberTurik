# Шляхи (API Specification)

Специфікація ендпоінтів **CyberTurik**. Усі захищені маршрути вимагають заголовок `x-api-key: <uuid>` із правами `admin` у таблиці `api_key`.

## Загальні

### `GET /ping`

Тест зв'язку з бекендом.

- Output: `200 OK`, `Hello world!` (`text/plain`)

---

## `/players`

### `GET /players/`

Отримати список гравців з фільтрацією та пагінацією.

- Query:
  - `nickname` (`str`, optional) — пошук за підрядком
  - `country` (`CountryEnum`, optional)
  - `limit` (`int`, default `20`, `1..10000`)
  - `offset` (`int`, default `0`, `0..10000`)
- Output:

```json
{
  "players": [
    {
      "player_id": "int",
      "nickname": "str"
    }
  ]
}
```

### `GET /players/{player_id}`

Отримати повні дані про конкретного гравця.

- Path: `player_id` (`int`)
- Output:

```json
{
  "player_id": "int",
  "nickname": "str",
  "first_name": "str",
  "last_name": "str",
  "date_of_birth": "date",
  "country": "CountryEnum"
}
```

### `POST /players/new` _(Вимагає прав адміна)_

Додати нового гравця.

- Input:

```json
{
  "nickname": "str",
  "first_name": "str",
  "last_name": "str",
  "date_of_birth": "date",
  "country": "CountryEnum"
}
```

- Output:

```json
{
  "player_id": "int",
  "nickname": "str",
  "first_name": "str",
  "last_name": "str",
  "date_of_birth": "date",
  "country": "CountryEnum"
}
```

### `POST /players/{player_id}/retire` _(Вимагає прав адміна)_

Завершити кар'єру гравця (виставляє `leave_date` для всіх активних командних складів).

- Path: `player_id` (`int`)
- Output:

```json
{
  "player_id": "int",
  "nickname": "str"
}
```

### `POST /players/{player_id}/joinTeam` _(Вимагає прав адміна)_

Додати гравця до командного складу в конкретній грі.

- Path: `player_id` (`int`)
- Input:

```json
{
  "team_id": "int",
  "game_id": "int",
  "team_role": "RoleEnum (default: 'Player')",
  "join_date": "date (default: today)"
}
```

- Output:

```json
{
  "player_id": "int",
  "nickname": "str",
  "team_id": "int",
  "team_name": "str",
  "game_id": "int",
  "game_name": "str"
}
```

### `POST /players/{player_id}/leaveTeam` _(Вимагає прав адміна)_

Прибрати гравця з командного складу.

- Path: `player_id` (`int`)
- Input:

```json
{
  "team_id": "int",
  "game_id": "int"
}
```

- Output:

```json
{
  "player_id": "int",
  "nickname": "str",
  "team_id": "int",
  "team_name": "str",
  "game_id": "int",
  "game_name": "str"
}
```

### `PATCH /players/{player_id}/changeTeam` _(Вимагає прав адміна)_

Змінити команду гравця в межах дисципліни.

- Path: `player_id` (`int`)
- Input:

```json
{
  "game_id": "int",
  "new_team_id": "int",
  "role": "RoleEnum (default: 'Player')"
}
```

- Output:

```json
{
  "player_id": "int",
  "nickname": "str",
  "role": "RoleEnum",
  "team_id": "int",
  "team_name": "str",
  "game_id": "int",
  "game_name": "str"
}
```

### `PATCH /players/{player_id}/promote` _(Вимагає прав адміна)_

Підвищити гравця до `Captain` та понизити попереднього капітана до `Player`.

- Path: `player_id` (`int`)
- Input:

```json
{
  "team_id": "int",
  "game_id": "int"
}
```

- Output:

```json
{
  "player_id": "int",
  "nickname": "str",
  "role": "RoleEnum",
  "team_id": "int",
  "team_name": "str",
  "game_id": "int",
  "game_name": "str"
}
```

### `PATCH /players/{player_id}/demote` _(Вимагає прав адміна)_

Понизити гравця з `Captain` до `Player`.

- Path: `player_id` (`int`)
- Input:

```json
{
  "team_id": "int",
  "game_id": "int"
}
```

- Output:

```json
{
  "player_id": "int",
  "nickname": "str",
  "role": "RoleEnum",
  "team_id": "int",
  "team_name": "str",
  "game_id": "int",
  "game_name": "str"
}
```

### `DELETE /players/{player_id}` _(Вимагає прав адміна)_

Видалити гравця.

- Path: `player_id` (`int`)
- Output:

```json
{
  "player_id": "int",
  "nickname": "str",
  "first_name": "str",
  "last_name": "str",
  "date_of_birth": "date",
  "country": "CountryEnum"
}
```

---

## `/teams`

### `GET /teams/`

Отримати список команд з фільтрацією та пагінацією.

- Query: `name` (`str`, optional), `country` (`CountryEnum`, optional), `limit` (`int`, default `20`), `offset` (`int`, default `0`)
- Output:

```json
{
  "teams": [
    {
      "team_id": "int",
      "team_name": "str",
      "country": "CountryEnum"
    }
  ]
}
```

### `GET /teams/{team_id}`

Отримати інформацію про команду та список її ігор.

- Path: `team_id` (`int`)
- Output:

```json
{
  "team_id": "int",
  "team_name": "str",
  "country": "CountryEnum",
  "games": [
    {
      "game_id": "int",
      "game_name": "str",
      "game_genre": "GameGenre"
    }
  ]
}
```

### `GET /teams/{team_id}/{game_id}`

Отримати активний склад команди у конкретній дисципліні.

- Path: `team_id` (`int`), `game_id` (`int`)
- Output:

```json
{
  "team_id": "int",
  "team_name": "str",
  "game_id": "int",
  "game_name": "str",
  "players": [
    {
      "player_id": "int",
      "nickname": "str",
      "role": "RoleEnum",
      "join_date": "date"
    }
  ]
}
```

### `GET /teams/{team_id}/{game_id}/lastActive`

Отримати дату останнього матчу команди у конкретній грі.

- Path: `team_id` (`int`), `game_id` (`int`)
- Output:

```json
{
  "game_id": "int",
  "game_name": "str",
  "team_id": "int",
  "team_name": "str",
  "last_active": "date | null"
}
```

### `POST /teams/new` _(Вимагає прав адміна)_

Додати нову команду.

- Input:

```json
{
  "team_name": "str",
  "team_country": "CountryEnum"
}
```

- Output:

```json
{
  "team_id": "int",
  "team_name": "str",
  "country": "CountryEnum"
}
```

### `POST /teams/{team_id}/newGame` _(Вимагає прав адміна)_

Створити новий склад команди для обраної гри разом зі списком гравців.

- Path: `team_id` (`int`)
- Input:

```json
{
  "game_id": "int",
  "players": [
    {
      "player_id": "int",
      "role": "RoleEnum (default: 'Player')",
      "join_date": "date (default: today)"
    }
  ]
}
```

- Output: `200 OK`

---

## `/games`

### `GET /games/`

Отримати список усіх відслідковуваних ігор.

- Query: `name` (`str`, optional), `genre` (`GameGenre`, optional), `limit` (`int`, default `20`), `offset` (`int`, default `0`)
- Output:

```json
{
  "games": [
    {
      "game_id": "int",
      "game_name": "str",
      "game_genre": "GameGenre"
    }
  ]
}
```

### `GET /games/teams/{game_id}`

Отримати список команд, які мають склад у вказаній грі.

- Path: `game_id` (`int`)
- Query: `limit` (`int`, default `20`), `offset` (`int`, default `0`)
- Output:

```json
{
  "teams": [
    {
      "team_id": "int",
      "team_name": "str",
      "country": "CountryEnum"
    }
  ]
}
```

### `GET /games/{game_id}`

Отримати інформацію про конкретну гру.

- Path: `game_id` (`int`)
- Output:

```json
{
  "game_id": "int",
  "game_name": "str",
  "game_genre": "GameGenre"
}
```

### `POST /games/new` _(Вимагає прав адміна)_

Додати нову відслідковувану гру.

- Input:

```json
{
  "game_name": "str",
  "game_genre": "GameGenre"
}
```

- Output:

```json
{
  "game_id": "int",
  "game_name": "str",
  "game_genre": "GameGenre"
}
```

---

## `/tournaments`

### `GET /tournaments/search`

Пошук турнірів за назвою, грою, статусом та датою старту.

- Query:
  - `q` (`str`, optional, `min_length=1`)
  - `game_id` (`int`, optional)
  - `status` (`TournamentStatus`, optional)
  - `date_from` (`datetime`, optional)
  - `limit` (`int`, default `20`, `1..100`)
  - `offset` (`int`, default `0`, `>= 0`)
- Output: список об'єктів з полями `tournament_id`, `tournament_name`, `start_date`, `status`, `game_id`, `game_name`, `orginizer_name`

### `POST /tournaments/` _(Вимагає прав адміна)_

Створити турнір разом із призовим фондом та спонсорами в одній транзакції.

- Input:

```json
{
  "game_id": "int",
  "orginizer_id": "int",
  "tournament_name": "str",
  "start_date": "datetime",
  "status": "TournamentStatus (default: 'planned')",
  "prizes": [
    {
      "place": "int (> 0)",
      "prize": "str"
    }
  ],
  "sponsors": [
    {
      "sponsor_name": "str",
      "budget": "Decimal (> 0)"
    }
  ]
}
```

- Output: `201 Created`

```json
{
  "tournament_id": "int",
  "game_id": "int",
  "orginizer_id": "int",
  "tournament_name": "str",
  "start_date": "datetime",
  "status": "TournamentStatus",
  "prizes": [
    {
      "place": "int",
      "prize": "str"
    }
  ],
  "sponsors": [
    {
      "sponsor_id": "int",
      "sponsor_name": "str",
      "budget": "Decimal | null"
    }
  ]
}
```

### `PATCH /tournaments/{tournament_id}/start` _(Вимагає прав адміна)_

Запустити турнір (зміна статусу на `happening` з блокуванням `FOR UPDATE` та перевіркою наявності >= 2 команд).

- Path: `tournament_id` (`int`)
- Output:

```json
{
  "tournament_id": "int",
  "status": "happening"
}
```

### `DELETE /tournaments/{tournament_id}` _(Вимагає прав адміна)_

Жорстке видалення скасованого (`cancelled`) турніру без завершених матчів із каскадним очищенням залежних записів.

- Path: `tournament_id` (`int`)
- Output:

```json
{
  "deleted_tournament_id": "int"
}
```

### `POST /tournaments/newAndOrginizer` _(Вимагає прав адміна)_

Створити нового організатора та турнір для нього в одній транзакції.

- Input:

```json
{
  "orginizer_name": "str",
  "game_id": "int",
  "tournament_name": "str",
  "start_date": "datetime",
  "status": "TournamentStatus (default: 'planned')",
  "prize": [
    {
      "place": "int",
      "prize": "str"
    }
  ]
}
```

- Output: створені об'єкти `orginizer` та `tournament`.

### `POST /tournaments/{tournament_id}/signUpTeams` - записати команди до турніру (Вимагає прав адміна)

- Path: `tournament_id` (`int`)

- Input:

```JSON
{
  "teams_id" : [ "int" ]
}
```

### `POST /tournaments/{tournament_id}/setPlace` - поставити місце в турнірі для команди (Вимагає прав адміна)

- Path: `tournament_id` (`int`)

- Input:

```JSON
{
  "team_id" : "int",
  "place" : "int"
}
```

- Output:

```JSON
{
  "team_id" : "int",
  "tournament_id" : "int",
  "place" : "int"
}
```

---

## `/matches`

### `GET /matches/{match_id}`

Отримати інформацію про матч.

- Path: `match_id` (`int`)
- Output:

```json
{
  "match_id": "int",
  "tournament_id": "int",
  "team1_id": "int",
  "team2_id": "int",
  "status": "MatchStatus",
  "winner_id": "int | null"
}
```

### `POST /matches/new` _(Вимагає прав адміна)_

Створити новий матч.

- Input:

```json
{
  "tournament_id": "int",
  "team1_id": "int",
  "team2_id": "int",
  "match_date": "datetime"
}
```

- Output:

```json
{
  "match_id": "int",
  "tournament_id": "int",
  "team1_id": "int",
  "team2_id": "int",
  "match_date": "datetime"
}
```

### `PATCH /matches/{match_id}/start` _(Вимагає прав адміна)_

Почати матч (зміна статусу на `in progress`).

- Path: `match_id` (`int`)
- Output:

```json
{
  "match_id": "int",
  "tournament_id": "int",
  "team1_id": "int",
  "team2_id": "int",
  "match_date": "datetime"
}
```

### `POST /matches/{match_id}/winner` _(Вимагає прав адміна)_

Визначити переможця матчу (зміна статусу на `finished`).

- Path: `match_id` (`int`)
- Input:

```json
{
  "team_id": "int"
}
```

- Output:

```json
{
  "match_id": "int",
  "tournament_id": "int",
  "team1_id": "int",
  "team2_id": "int",
  "status": "MatchStatus",
  "winner_id": "int | null"
}
```

### `PATCH /matches/{match_id}/cancel` _(Вимагає прав адміна)_

Відмінити матч (зміна статусу на `cancelled`).

- Path: `match_id` (`int`)
- Output:

```json
{
  "match_id": "int",
  "tournament_id": "int",
  "team1_id": "int",
  "team2_id": "int",
  "status": "MatchStatus",
  "winner_id": "int | null"
}
```

---

## `/orginizers`

### `GET /orginizers/`

Отримати всіх організаторів.

- Output: список `{ "orginizer_id": "int", "orginizer_name": "str" }`

### `GET /orginizers/{orginizer_name}`

Отримати інформацію про організатора за назвою.

- Path: `orginizer_name` (`str`, `1..34` символів)
- Output:

```json
{
  "orginizer_id": "int",
  "orginizer_name": "str"
}
```

### `GET /orginizers/{orginizer_name}/last_active`

Отримати дату останнього турніру організатора.

- Path: `orginizer_name` (`str`, `1..34` символів)
- Output:

```json
{
  "orginizer_name": "str",
  "start_date": "datetime"
}
```

### `POST /orginizers/` _(Вимагає прав адміна)_

Створити нового організатора.

- Input:

```json
{
  "orginizer_name": "str"
}
```

- Output:

```json
{
  "orginizer_id": "int",
  "orginizer_name": "str"
}
```

---

## `/sponsor`

### `PATCH /sponsor/{sponsor_id}/budget` _(Вимагає прав адміна)_

Оновити бюджет спонсора.

- Path: `sponsor_id` (`int`)
- Query: `budget` (`Decimal`, `>= 0`)
- Output:

```json
{
  "sponsor_id": "int",
  "sponsor_name": "str",
  "budget": "Decimal",
  "tournament_id": "int"
}
```

### `DELETE /sponsor/{sponsor_id}` _(Вимагає прав адміна)_

Видалити спонсора.

- Path: `sponsor_id` (`int`)
- Output:

```json
{
  "sponsor_id": "int",
  "sponsor_name": "str",
  "budget": "Decimal",
  "tournament_id": "int"
}
```

### `GET /sponsor/filter`

Пошук спонсорів за мінімальним бюджетом.

- Query: `min_budget` (`Decimal`, default `0`), `limit` (`int`, default `20`)
- Output: список об'єктів `{ "sponsor_id", "sponsor_name", "budget", "tournament_id", "tournament_name" }`

### `GET /sponsor/analytics/orginizer`

Аналітика спонсорів за організаторами (кількість спонсорів >= 2).

- Output: список `{ "orginizer_id", "orginizer_name", "sponsor_count", "total_budget", "average_budget" }`

---

## Аналітика

### `GET /analitics/games/activity` _(Вимагає прав адміна)_

Рейтинг популярності ігор за кількістю проведених матчів за останній рік.

- Output:

```json
{
  "rankings": [
    {
      "rank": "int",
      "game_name": "str",
      "match_count": "int"
    }
  ]
}
```

### `GET /analytics/tournaments/financial`

Фінансовий рейтинг ігор за обсягом спонсорських бюджетів, кількістю команд-учасниць та часткою ринку (`CTE` + віконні функції `DENSE_RANK`, `SUM() OVER()`).

- Output: список ігор із полями `game_id`, `game_name`, `game_genre`, `tournaments_count`, `total_participating_teams`, `total_sponsor_budget`, `avg_sponsorship_size`, `budget_rank`, `market_share_percent`
