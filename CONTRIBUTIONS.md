# Внески членів команди:

## Вітер Захар:

- Поставив RestAPI з роз'ясненнями в його роботі для команди
- Поставив SQLAlchemy з роз'ясненнями в його роботі для команди
- Зробив Api систему та перевірку доступу
- Зробив систему для тестування
- Реалізував ендпоінти:
  - `GET /games`
  - `GET /games/teams/{game_name}`
  - `POST /games/new`
  - `GET /teams`
  - `GET /teams/{team_id}`
  - `GET /teams/{team_id}/{game_id}`
  - `POST /teams/new`
  - `POST /teams/{team_id}/newGame`
  - `GET /players`
  - `GET /players/{player_id}`
  - `POST /players/new`
  - `POST /players/{player_id}/retire`
  - `POST /players/{player_id}/joinTeam`
  - `POST /players/{player_id}/leaveTeam`
  - `PATCH /players/{player_id}/changeTeam `
  - `PATCH /player/{player_id}/promote`
  - `PATCH /player/{player_id}/demote`
  - `DELETE /player/{player_id}`
  - `GET /matches/{match_id}`
  - `POST /matches/new`
  - `PATCH /matches/{match_id}/start`
  - `POST /matches/{match_id}/winner`
  - `PATCH /matches/{match_id}/cancel`
  - `GET /analytics/games/activity`

## Драшпуль Олександр:

- Реалізував ендпоінти:
  - `POST /tournaments/`
  - `PATCH /tournaments/{tournament_id}/start`
  - `DELETE /tournaments/{tournament_id}`
  - `GET /tournaments/by-game/{game_id}`, `GET /tournaments/search`
  - `GET /tournaments/analytics/financial`

## Колодій Олександр:

- Ендпоінти:
  -`POST /tournament/newAndOrginizer`
  -`PATCH /sponsor/{sponsor_id}/budget`
  -`DELETE /sponsor/{sponsor_id}`
  -`GET /sponsor/analytics/orginizer`
  -`GET /orginizers`
  -`GET /orginizers/{orginizer_name}`
  -`GET /orginizers/{orginizer_name}/last_active`
  -`POST /orginizers/new`
  -`POST /orginizers/newAndTournament`