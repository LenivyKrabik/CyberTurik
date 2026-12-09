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

GET /games/teams/{game_name} - всі команди з дисципліни

POST /games/new - додати нову відслідковуєму гру

## /tournaments

GET /tournaments - всі турніри в базі

GET /tournaments/{tournament_id} - інформація про конкретний турнір
GET /tournaments/{tournament_id}/teams - лише команди учасники

GET /tournaments/active - активні турніри
GET /tournaments/active/{game_name} - активні турніри по грі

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

Ось туто треба придумати і позаписувати якоїсь складної шляпи

GET /analitics
