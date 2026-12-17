# Внески членів команди:

## Вітер Захар:

- Поставив RestAPI з роз'ясненнями в його роботі для команди
- Поставив SQLAlchemy з роз'ясненнями в його роботі для команди
- Зробив Api систему та перевірку доступу
- Зробив систему для тестування
- Реалізував шляхи:
  - `GET /games`
  - `GET /games/teams/{game_name}`
  - `POST /games/new`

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