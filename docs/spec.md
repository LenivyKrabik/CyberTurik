# Шляхи

Коли робите реалізацію шляху, будь ласка, подумайте, і запишіть сюда, які дані йдуть на вхід/вихід, і подумайте про те чи доречно тут використати querry параметри, і якщо так то і про них напишіть

GET /ping - тест зв'язку з бекендом / роботи бекенду

<<<<<<< HEAD
### `GET /ping`

Тест зв'язку з бекендом.
=======
## /players
>>>>>>> 1c2c932cf0e7f4aebc8204023d4aef21a3f75763

GET /players/ - всі гравці

<<<<<<< HEAD
---

## `/players`

### `GET /players/`

Отримати список гравців з фільтрацією та пагінацією.

- Query:
  - `nickname` (`str`, optional) — пошук за підрядком
  - `country` (`CountryEnum`, optional)
  - `limit` (`int`, default `20`, `1..10000`)
  - `offset` (`int`, default `0`, `0..10000`)
=======
- Query: `nickname` (str, optional), `country` (CountryEnum, optional), `limit` (int, default 20), `offset` (int, default 0)
>>>>>>> 1c2c932cf0e7f4aebc8204023d4aef21a3f75763
- Output:

```JSON
{
  "players" : [
    {
      "player_id" : "int",
      "nickname" : "str"
    }
  ]
}
```

<<<<<<< HEAD
### `GET /players/{player_id}`

Отримати повні дані про конкретного гравця.
=======
GET /players/{player_id} - дані про конкретного гравця
>>>>>>> 1c2c932cf0e7f4aebc8204023d4aef21a3f75763

- Path: `player_id` (int)
- Output:

```JSON
{
  "player_id" : "int",
  "nickname" : "str",
  "first_name" : "str",
  "last_name" : "str",
  "date_of_birth" : "date",
  "country" : "CountryEnum"
}
```

<<<<<<< HEAD
### `POST /players/new` _(Вимагає прав адміна)_

Додати нового гравця.
=======
POST /players/new - додати нового гравця
>>>>>>> 1c2c932cf0e7f4aebc8204023d4aef21a3f75763

- Input:

```JSON
{
  "nickname" : "str",
  "first_name" : "str",
  "last_name" : "str",
  "date_of_birth" : "date",
  "country" : "CountryEnum"
}
```

- Output:

```JSON
{
  "player_id" : "int",
  "nickname" : "str",
  "first_name" : "str",
  "last_name" : "str",
  "date_of_birth" : "date",
  "country" : "CountryEnum"
}
```

<<<<<<< HEAD
### `POST /players/{player_id}/retire` _(Вимагає прав адміна)_

Завершити кар'єру гравця (виставляє `leave_date` для всіх активних командних складів).
=======
POST /players/{player_id}/retire - закінчити кар'єру гравця
>>>>>>> 1c2c932cf0e7f4aebc8204023d4aef21a3f75763

- Path: `player_id` (int)
- Output:

```JSON
{
  "player_id" : "int",
  "nickname" : "str"
}
```

<<<<<<< HEAD
### `POST /players/{player_id}/joinTeam` _(Вимагає прав адміна)_

Додати гравця до командного складу в конкретній грі.
=======
POST /players/{player_id}/joinTeam - додати до команди
>>>>>>> 1c2c932cf0e7f4aebc8204023d4aef21a3f75763

- Path: `player_id` (int)
- Input:

```JSON
{
  "team_id" : "int",
  "game_id" : "int",
  "team_role" : "RoleEnum(optional)",
  "join_date" : "date(optional)"
}
```

- Output:

```JSON
{
  "player_id" : "int",
  "nickname" : "str",
  "team_id" : "int",
  "team_name" : "str",
  "game_id" : "int",
  "game_name" : "str"
}
```

<<<<<<< HEAD
### `POST /players/{player_id}/leaveTeam` _(Вимагає прав адміна)_

Прибрати гравця з командного складу.
=======
POST /players/{player_id}/leaveTeam - прибрати з команди
>>>>>>> 1c2c932cf0e7f4aebc8204023d4aef21a3f75763

- Path: `player_id` (int)
- Input:

```JSON
{
  "team_id" : "int",
  "game_id" : "int"
}
```

- Output:

```JSON
{
  "player_id" : "int",
  "nickname" : "str",
  "team_id" : "int",
  "team_name" : "str",
  "game_id" : "int",
  "game_name" : "str"
}
```

<<<<<<< HEAD
### `PATCH /players/{player_id}/changeTeam` _(Вимагає прав адміна)_

Змінити команду гравця в межах дисципліни.
=======
PATCH /players/{player_id}/changeTeam - змінити команду гравця
>>>>>>> 1c2c932cf0e7f4aebc8204023d4aef21a3f75763

- Path: `player_id` (int)
- Input:

```JSON
{
  "game_id" : "int",
  "new_team_id" : "int",
  "role" : "RoleEnum(optional)"
}
```

- Output:

```JSON
{
  "player_id" : "int",
  "nickname" : "str",
  "role" : "RoleEnum",
  "team_id" : "int",
  "team_name" : "str",
  "game_id" : "int",
  "game_name" : "str"
}
```

<<<<<<< HEAD
### `PATCH /players/{player_id}/promote` _(Вимагає прав адміна)_

Підвищити гравця до `Captain` та понизити попереднього капітана до `Player`.
=======
PATCH /players/{player_id}/promote - підвищити гравця до командира та понизити колишнього командира
>>>>>>> 1c2c932cf0e7f4aebc8204023d4aef21a3f75763

- Path: `player_id` (int)
- Input:

```JSON
{
  "team_id" : "int",
  "game_id" : "int"
}
```

- Output:

```JSON
{
  "player_id" : "int",
  "nickname" : "str",
  "role" : "RoleEnum",
  "team_id" : "int",
  "team_name" : "str",
  "game_id" : "int",
  "game_name" : "str"
}
```

<<<<<<< HEAD
### `PATCH /players/{player_id}/demote` _(Вимагає прав адміна)_

Понизити гравця з `Captain` до `Player`.
=======
PATCH /players/{player_id}/demote - понизити гравця з командира
>>>>>>> 1c2c932cf0e7f4aebc8204023d4aef21a3f75763

- Path: `player_id` (int)
- Input:

```JSON
{
  "team_id" : "int",
  "game_id" : "int"
}
```

- Output:

```JSON
{
  "player_id" : "int",
  "nickname" : "str",
  "role" : "RoleEnum",
  "team_id" : "int",
  "team_name" : "str",
  "game_id" : "int",
  "game_name" : "str"
}
```

<<<<<<< HEAD
### `DELETE /players/{player_id}` _(Вимагає прав адміна)_

Видалити гравця.
=======
DELETE /players/{player_id} - видалити гравця
>>>>>>> 1c2c932cf0e7f4aebc8204023d4aef21a3f75763

- Path: `player_id` (int)
- Output:

```JSON
{
  "player_id" : "int",
  "nickname" : "str",
  "first_name" : "str",
  "last_name" : "str",
  "date_of_birth" : "date",
  "country" : "CountryEnum"
}
```

## /teams

GET /teams/ - всі команди

<<<<<<< HEAD
### `GET /teams/`

Отримати список команд з фільтрацією та пагінацією.

- Query: `name` (`str`, optional), `country` (`CountryEnum`, optional), `limit` (`int`, default `20`), `offset` (`int`, default `0`)
=======
- Query: `name` (str, optional), `country` (str, optional), `limit` (int, default 20), `offset` (int, default 0)
>>>>>>> 1c2c932cf0e7f4aebc8204023d4aef21a3f75763
- Output:

```JSON
{
  "teams" : [
    {
      "team_id": "int",
      "team_name": "str",
      "country": "CountryEnum"
    }
  ]
}
```

<<<<<<< HEAD
### `GET /teams/{team_id}`

Отримати інформацію про команду та список її ігор.
=======
GET /teams/{team_id} - інформація про команду
>>>>>>> 1c2c932cf0e7f4aebc8204023d4aef21a3f75763

- Path: `team_id` (int)
- Output:

```JSON
{
  "team_id" : "int",
  "team_name" : "str",
  "country" : "CountryEnum",
  "games" : [
    {
      "game_id" : "int",
      "game_name" : "str",
      "game_genre" : "GameGenre"
    }
  ]
}
```

<<<<<<< HEAD
### `GET /teams/{team_id}/{game_id}`

Отримати активний склад команди у конкретній дисципліні.
=======
GET /teams/{team_id}/{game_id} - інформація про команду з дисципліни
>>>>>>> 1c2c932cf0e7f4aebc8204023d4aef21a3f75763

- Path: `team_id` (int), `game_id` (int)
- Output:

```JSON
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

<<<<<<< HEAD
### `GET /teams/{team_id}/{game_id}/lastActive`

Отримати дату останнього матчу команди у конкретній грі.
=======
GET /teams/{team_id}/{game_id}/lastActive - остання активність команди у грі
>>>>>>> 1c2c932cf0e7f4aebc8204023d4aef21a3f75763

- Path: `team_id` (int), `game_id` (int)
- Output:

```JSON
{
  "game_id" : "int",
  "game_name" : "str",
  "team_id" : "int",
  "team_name" : "str",
  "last_active" : "date"
}
```

<<<<<<< HEAD
### `POST /teams/new` _(Вимагає прав адміна)_

Додати нову команду.
=======
POST /teams/new - додати нову команду
>>>>>>> 1c2c932cf0e7f4aebc8204023d4aef21a3f75763

- Input:

```JSON
{
  "team_name" : "str",
  "team_country" : "CountryEnum"
}
```

- Output:

```JSON
{
  "team_id" : "int",
  "team_name" : "str",
  "country" : "CountryEnum"
}
```

<<<<<<< HEAD
### `POST /teams/{team_id}/newGame` _(Вимагає прав адміна)_

Створити новий склад команди для обраної гри разом зі списком гравців.
=======
POST /teams/{team_id}/newGame - додати гру команді
>>>>>>> 1c2c932cf0e7f4aebc8204023d4aef21a3f75763

- Path: `team_id` (int)
- Input:

```JSON
{
  "game_id" : "int",
  "players" : [
    {
      "player_id" : "int",
      "role" : "RoleEnum(optional)",
      "join_date" : "date(optional)"
    }
  ]
}
```

## /games

GET /games/ - всі відслідковувані ігри

<<<<<<< HEAD
## `/games`

### `GET /games/`

Отримати список усіх відслідковуваних ігор.

- Query: `name` (`str`, optional), `genre` (`GameGenre`, optional), `limit` (`int`, default `20`), `offset` (`int`, default `0`)
=======
- Query: `name` (str, optional), `genre` (GameGenre, optional), `limit` (int, default 20), `offset` (int, default 0)
>>>>>>> 1c2c932cf0e7f4aebc8204023d4aef21a3f75763
- Output:

```JSON
{
  "games" : [
    {
      "game_id" : "int",
      "game_name" : "str",
      "game_genre": "GameGenre"
    }
  ]
}
```

<<<<<<< HEAD
### `GET /games/teams/{game_id}`

Отримати список команд, які мають склад у вказаній грі.
=======
GET /games/teams/{game_id} - всі команди з дисципліни
>>>>>>> 1c2c932cf0e7f4aebc8204023d4aef21a3f75763

- Path: `game_id` (int)
- Query: `limit` (int, default 20), `offset` (int, default 0)
- Output:

```JSON
{
  "teams" : [
    {
      "team_id": "int",
      "team_name": "str",
      "country": "CountryEnum"
    }
  ]
}
```

<<<<<<< HEAD
### `GET /games/{game_id}`

Отримати інформацію про конкретну гру.
=======
POST /games/new - додати нову відслідковуєму гру

- Input:

```JSON
{
  "game_name" : "str",
  "game_genre" : "GameGenre"
}
```
>>>>>>> 1c2c932cf0e7f4aebc8204023d4aef21a3f75763

- Output:

```JSON
{
  "game_id" : "int",
  "game_name" : "str",
  "game_genre" : "GameGenre"
}
```

GET /games/{game_id} - інформація про гру

- Path: `game_id` (int)
- Output:

```JSON
{
  "game_id" : "int",
  "game_name" : "str",
  "game_genre": "GameGenre"
}
```

<<<<<<< HEAD
### `POST /games/new` _(Вимагає прав адміна)_

Додати нову відслідковувану гру.
=======
## /tournaments
>>>>>>> 1c2c932cf0e7f4aebc8204023d4aef21a3f75763

GET /tournaments/search - пошук турнірів за назвою та датою старту

- Query: `q` (str, optional), `game_id` (int, optional), `status` (TournamentStatus, optional), `date_from` (datetime, optional), `limit` (int, default 20), `offset` (int, default 0)
- Output: відсортований список знайдених турнірів з організатором

POST /tournaments/ - створити турнір разом із призовим фондом та спонсорами в одній транзакції

- Input (JSON): `game_id`, `orginizer_id`, `tournament_name`, `start_date`, `status`, масив `prizes` (`place`, `prize`), масив `sponsors` (`sponsor_name`, `budget`)
- Output: створений турнір із підвантаженими списками `prizes` та `sponsors` (201 Created)

PATCH /tournaments/{tournament_id}/start - запустити турнір (зміна статусу на `happening` з блокуванням `FOR UPDATE` та перевіркою наявності >= 2 команд і >= 1 призу)

- Path: `tournament_id` (int)
- Output: `{"tournament_id": int, "status": "happening"}`

<<<<<<< HEAD
### `GET /tournaments/search`

Пошук турнірів за назвою, грою, статусом та датою старту.
=======
DELETE /tournaments/{tournament_id} - жорстке видалення скасованого (`cancelled`) турніру без зіграних матчів із каскадним очищенням призів, спонсорів та заявок
>>>>>>> 1c2c932cf0e7f4aebc8204023d4aef21a3f75763

- Path: `tournament_id` (int)
- Output: `{"deleted_tournament_id": int}`

<<<<<<< HEAD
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
=======
POST /tournaments/newAndOrginizer - новий турнір і його організатор
Input:
```JSON
>>>>>>> 1c2c932cf0e7f4aebc8204023d4aef21a3f75763
{
  "orginizer_name": "str",
  "game_id": "int",
  "tournament_name": "str",
  "start_date": "datetime",
  "status": "TournamentStatus"
}
```
Output:
```JSON
{
  "orginizer": {
    "orginizer_id": "int",
    "orginizer_name": "str"
  },
  "tournament": {
    "tournament_id": "int",
    "game_id": "int",
    "orginizer_id": "int",
    "tournament_name": "str",
    "start_date": "datetime",
    "status": "TournamentStatus"
  }
}
```

## /matches

<<<<<<< HEAD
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
=======
GET /matches/{match_id} - інформація про матч

- Path: `match_id` (int)
>>>>>>> 1c2c932cf0e7f4aebc8204023d4aef21a3f75763
- Output:

```JSON
{
  "match_id" : "int",
  "tournament_id" : "int",
  "team1_id" : "int",
  "team2_id" : "int",
  "status": "MatchStatus",
  "winner_id": "int | None"
}
```

<<<<<<< HEAD
### `POST /matches/new` _(Вимагає прав адміна)_

Створити новий матч.
=======
POST /matches/new - новий матч
>>>>>>> 1c2c932cf0e7f4aebc8204023d4aef21a3f75763

- Input:

```JSON
{
  "tournament_id" : "int",
  "team1_id" : "int",
  "team2_id" : "int",
  "match_date" : "datetimez"
}
```

- Output:

```JSON
{
  "match_id" : "int",
  "tournament_id" : "int",
  "team1_id" : "int",
  "team2_id" : "int",
  "match_date" : "datetimez"
}
```

<<<<<<< HEAD
### `PATCH /matches/{match_id}/start` _(Вимагає прав адміна)_

Почати матч (зміна статусу на `in progress`).
=======
PATCH /matches/{match_id}/start - почати матч
>>>>>>> 1c2c932cf0e7f4aebc8204023d4aef21a3f75763

- Path: `match_id` (int)
- Output:

```JSON
{
  "match_id" : "int",
  "tournament_id" : "int",
  "team1_id" : "int",
  "team2_id" : "int",
  "match_date" : "datetimez"
}
```

<<<<<<< HEAD
### `POST /matches/{match_id}/winner` _(Вимагає прав адміна)_

Визначити переможця матчу (зміна статусу на `finished`).
=======
POST /matches/{match_id}/winner - визначити переможця матчу
>>>>>>> 1c2c932cf0e7f4aebc8204023d4aef21a3f75763

- Path: `match_id` (int)
- Input:

```JSON
{
  "team_id" : "int"
}
```

- Output:

```JSON
{
  "match_id" : "int",
  "tournament_id" : "int",
  "team1_id" : "int",
  "team2_id" : "int",
  "status": "MatchStatus",
  "winner_id": "int | None"
}
```

<<<<<<< HEAD
### `PATCH /matches/{match_id}/cancel` _(Вимагає прав адміна)_

Відмінити матч (зміна статусу на `cancelled`).
=======
PATCH /matches/{match_id}/cancel - відмінити матч
>>>>>>> 1c2c932cf0e7f4aebc8204023d4aef21a3f75763

- Path: `match_id` (int)

```JSON
{
  "match_id" : "int",
  "tournament_id" : "int",
  "team1_id" : "int",
  "team2_id" : "int",
  "status": "MatchStatus",
  "winner_id": "int | None"
}
```

## /orginizers

<<<<<<< HEAD
## `/orginizers`

### `GET /orginizers/`

Отримати всіх організаторів.

- Output: список `{ "orginizer_id": "int", "orginizer_name": "str" }`

### `GET /orginizers/{orginizer_name}`

Отримати інформацію про організатора за назвою.

- Path: `orginizer_name` (`str`, `1..34` символів)
- Output:

```json
=======
GET /orginizers/ - всі організатори
Output:
```JSON
>>>>>>> 1c2c932cf0e7f4aebc8204023d4aef21a3f75763
{
  "orginizer_id": "int",
  "orginizer_name": "str"
}
```

<<<<<<< HEAD
### `GET /orginizers/{orginizer_name}/last_active`

Отримати дату останнього турніру організатора.
=======
GET /orginizers/{orginizer_name} - інформація про організатора
Path: `orginizer_name` (str, 1–34 characters)
Output:
```JSON
{
  "orginizer_id": "int",
  "orginizer_name": "str"
}
```
>>>>>>> 1c2c932cf0e7f4aebc8204023d4aef21a3f75763

GET /orginizers/{orginizer_name}/last_active - остання активність організатора
Path: `orginizer_name` (str, 1–34 characters)
Output:
```JSON
{
  "orginizer_name": "str",
  "start_date": "datetime"
}
```

<<<<<<< HEAD
### `POST /orginizers/` _(Вимагає прав адміна)_

Створити нового організатора.

- Input:

```json
=======
POST /orginizers/ - новий організатор
Input:
```JSON
>>>>>>> 1c2c932cf0e7f4aebc8204023d4aef21a3f75763
{
  "orginizer_name": "str"
}
```
Output:
```JSON
{
  "orginizer_id": "int",
  "orginizer_name": "str"
}
```

## /sponsor

<<<<<<< HEAD
## `/sponsor`

### `PATCH /sponsor/{sponsor_id}/budget` _(Вимагає прав адміна)_

Оновити бюджет спонсора.

- Path: `sponsor_id` (`int`)
- Query: `budget` (`Decimal`, `>= 0`)
- Output:

```json
=======
DELETE /sponsor/{sponsor_id} - видалити спонсора
Path: `sponsor_id` (int)
Output:
```JSON
>>>>>>> 1c2c932cf0e7f4aebc8204023d4aef21a3f75763
{
  "sponsor_id": "int",
  "sponsor_name": "str",
  "budget": "Decimal",
  "tournament_id": "int"
}
```

<<<<<<< HEAD
### `DELETE /sponsor/{sponsor_id}` _(Вимагає прав адміна)_

Видалити спонсора.

- Path: `sponsor_id` (`int`)
- Output:

```json
=======
PATCH /sponsor/{sponsor_id}/budget - оновити бюджет спонсора
Path: `sponsor_id` (int)
Query: `budget` (Decimal)
Output:
```JSON
>>>>>>> 1c2c932cf0e7f4aebc8204023d4aef21a3f75763
{
  "sponsor_id": "int",
  "sponsor_name": "str",
  "budget": "Decimal",
  "tournament_id": "int"
}
```

<<<<<<< HEAD
### `GET /sponsor/filter`

Пошук спонсорів за мінімальним бюджетом.
=======
GET /sponsor/filter - пошук спонсорів за мінімальним бюджетом
Query: `min_budget` (Decimal, default 0), `limit` (int, default 20)
Output:
```JSON
{
  "sponsor_id": "int",
  "sponsor_name": "str",
  "budget": "Decimal",
  "tournament_id": "int",
  "tournament_name": "str"
}
```
>>>>>>> 1c2c932cf0e7f4aebc8204023d4aef21a3f75763

## /analitics

<<<<<<< HEAD
### `GET /sponsor/analytics/orginizer`

Аналітика спонсорів за організаторами (кількість спонсорів >= 2).
=======
GET /analytics/tournaments/financial - фінансовий рейтинг ігор за обсягом спонсорських бюджетів, кількістю команд-учасниць та часткою ринку (CTE + віконні функції `DENSE_RANK`, `SUM() OVER()`)
>>>>>>> 1c2c932cf0e7f4aebc8204023d4aef21a3f75763

- Input: без параметрів
- Output: список ігор із полями `game_id`, `game_name`, `game_genre`, `tournaments_count`, `total_participating_teams`, `total_sponsor_budget`, `avg_sponsorship_size`, `budget_rank`, `market_share_percent`

<<<<<<< HEAD
---

## Аналітика

### `GET /analitics/games/activity` _(Вимагає прав адміна)_

Рейтинг популярності ігор за кількістю проведених матчів за останній рік.
=======
GET /analitics/games/activity - рейтинг популярності ігор по кількості проведених матчів
>>>>>>> 1c2c932cf0e7f4aebc8204023d4aef21a3f75763

- Output:

```JSON
{
  "rankings" : [
    {
      "rank" : "int",
      "game_name" : "str",
      "match_count" : "int"
    }
  ]
}
```

<<<<<<< HEAD
### `GET /analytics/tournaments/financial`

Фінансовий рейтинг ігор за обсягом спонсорських бюджетів, кількістю команд-учасниць та часткою ринку (`CTE` + віконні функції `DENSE_RANK`, `SUM() OVER()`).

- Output: список ігор із полями `game_id`, `game_name`, `game_genre`, `tournaments_count`, `total_participating_teams`, `total_sponsor_budget`, `avg_sponsorship_size`, `budget_rank`, `market_share_percent`
=======
GET /sponsor/analytics/orginizer - аналітика спонсорів за організаторами
Output:
```JSON
{
  "orginizer_id": "int",
  "orginizer_name": "str",
  "sponsor_count": "int",
  "total_budget": "Decimal",
  "average_budget": "Decimal"
}
```
>>>>>>> 1c2c932cf0e7f4aebc8204023d4aef21a3f75763
