mock_data_sql = '''-- 1. Games
INSERT INTO game (game_name, game_genre) VALUES
('Counter-Strike 2', 'FPS'),
('Dota 2', 'MOBA'),
('StarCraft II', 'RTS'),
('Hearthstone', 'card game');

-- 2. Organizers (keeping schema spelling 'orginizer')
INSERT INTO orginizer (orginizer_name) VALUES
('ESL Gaming'),
('BLAST Premier'),
('PGL Esports'),
('DreamHack');

-- 3. Players
INSERT INTO player (nickname, first_name, last_name, country, date_of_birth) VALUES
('s1mple', 'Oleksandr', 'Kostyliev', 'Ukraine', '1997-10-02'),
('b1t', 'Valerii', 'Vakhovskyi', 'Ukraine', '2003-01-05'),
('Aleksib', 'Aleksi', 'Virolainen', 'Other', '1997-03-30'),
('ZywOo', 'Mathieu', 'Herbaut', 'Other', '2000-11-09'),
('apEX', 'Dan', 'Madesclaire', 'Other', '1993-02-22'),
('FalleN', 'Gabriel', 'Toledo', 'Brazil', '1991-05-30'),
('KSCERATO', 'Kaike', 'Cerato', 'Brazil', '1999-09-12'),
('Yatoro', 'Illya', 'Mulyarchuk', 'Ukraine', '2003-03-12'),
('Miposhka', 'Yaroslav', 'Naidenov', 'Other', '1997-11-30'),
('Ame', 'Wang', 'Chunyu', 'China', '1997-04-07'),
('XinQ', 'Zhao', 'Zixing', 'China', '1998-07-06'),
('zai', 'Ludwig', 'Wåhlberg', 'Sweden', '1997-08-05'),
('Insania', 'Aydin', 'Sarkohi', 'Sweden', '1994-06-18'),
('Clem', 'Clément', 'Desplanches', 'Other', '2002-04-08'),
('Serral', 'Joona', 'Sotala', 'Other', '1998-03-22'),
('Thijs', 'Thijs', 'Molendijk', 'Other', '1994-08-18');

-- 4. Teams
INSERT INTO team (team_name, country) VALUES
('Natus Vincere', 'Ukraine'),
('Team Vitality', 'Other'),
('FURIA Esports', 'Brazil'),
('Team Spirit', 'Other'),
('Xtreme Gaming', 'China'),
('Team Liquid', 'USA');

-- 5. Game Teams (Rosters per game)
-- IDs: 1=NAVI CS2, 2=Vitality CS2, 3=FURIA CS2, 4=Liquid CS2, 5=Spirit Dota2, 6=Xtreme Dota2, 7=Liquid Dota2, 8=Liquid SC2, 9=Liquid HS
INSERT INTO game_team (game_id, team_id) VALUES
(1, 1), -- 1: Natus Vincere (CS2)
(1, 2), -- 2: Team Vitality (CS2)
(1, 3), -- 3: FURIA Esports (CS2)
(1, 6), -- 4: Team Liquid (CS2)
(2, 4), -- 5: Team Spirit (Dota 2)
(2, 5), -- 6: Xtreme Gaming (Dota 2)
(2, 6), -- 7: Team Liquid (Dota 2)
(3, 6), -- 8: Team Liquid (StarCraft II)
(4, 6); -- 9: Team Liquid (Hearthstone)

-- 6. Team Players (Includes historical transfers & current active rosters)
INSERT INTO team_player (player_id, game_team_id, join_date, leave_date, team_role) VALUES
-- NAVI CS2
(1, 1, '2016-08-04', '2023-10-26', 'Player'), -- s1mple inactive/left
(2, 1, '2021-01-01', NULL, 'Player'),
(3, 1, '2023-06-30', NULL, 'Captain'),
-- Vitality CS2
(4, 2, '2018-10-08', NULL, 'Player'),
(5, 2, '2018-10-08', NULL, 'Captain'),
-- FURIA CS2
(6, 3, '2023-07-03', NULL, 'Captain'),
(7, 3, '2018-02-06', NULL, 'Player'),
-- Team Spirit Dota 2
(8, 5, '2020-12-19', NULL, 'Player'),
(9, 5, '2020-12-19', NULL, 'Captain'),
-- Xtreme Gaming Dota 2
(10, 6, '2023-12-11', NULL, 'Player'),
(11, 6, '2023-12-11', NULL, 'Captain'),
-- Team Liquid Dota 2
(12, 7, '2021-11-03', '2023-11-01', 'Player'),
(13, 7, '2019-10-02', NULL, 'Captain'),
-- Team Liquid SC2 & Hearthstone
(14, 8, '2020-02-11', NULL, 'Player'),
(16, 9, '2023-01-15', NULL, 'Player');

-- 7. Tournaments
-- IDs: 1=IEM Katowice (done), 2=Riyadh Masters (happening), 3=BLAST Fall Final (planned), 4=DreamHack SC2 (cancelled)
INSERT INTO tournament (game_id, orginizer_id, tournament_name, start_date, status) VALUES
(1, 1, 'IEM Katowice 2026', '2026-02-01 12:00:00+00', 'done'),
(2, 3, 'PGL Wallachia Season 4', '2026-12-10 10:00:00+00', 'happening'),
(1, 2, 'BLAST Premier World Final 2027', '2027-01-15 14:00:00+00', 'planned'),
(3, 4, 'DreamHack Masters Stockholm', '2026-08-20 09:00:00+00', 'cancelled');

-- 8. Game Matches
-- Tournament 1 (Done): Semis + Grand Final
INSERT INTO game_match (tournament_id, status, match_date) VALUES
(1, 'finished', '2026-02-08 15:00:00+00'), -- Match 1: Semi-final A
(1, 'finished', '2026-02-08 19:00:00+00'), -- Match 2: Semi-final B
(1, 'finished', '2026-02-09 17:00:00+00'), -- Match 3: Grand Final
-- Tournament 2 (Happening): Finished, In Progress, and Planned
(2, 'finished', '2026-12-12 11:00:00+00'),   -- Match 4
(2, 'in progress', '2026-12-14 00:00:00+00'),-- Match 5
(2, 'planned', '2026-12-15 16:00:00+00');    -- Match 6

-- 9. Match Participants
INSERT INTO match_participant (game_match_id, game_team_id, is_winner) VALUES
-- Match 1: NAVI vs FURIA (NAVI wins)
(1, 1, TRUE),
(1, 3, FALSE),
-- Match 2: Vitality vs Liquid CS2 (Vitality wins)
(2, 2, TRUE),
(2, 4, FALSE),
-- Match 3 (Grand Final): NAVI vs Vitality (NAVI wins)
(3, 1, TRUE),
(3, 2, FALSE),
-- Match 4: Team Spirit vs Liquid Dota 2 (Spirit wins)
(4, 5, TRUE),
(4, 7, FALSE),
-- Match 5 (Live): Xtreme Gaming vs Team Spirit (NULL while in progress)
(5, 6, NULL),
(5, 5, NULL),
-- Match 6 (Upcoming): Xtreme Gaming vs Liquid Dota 2 (NULL while planned)
(6, 6, NULL),
(6, 7, NULL);

-- 10. Prizes
INSERT INTO prize (tournament_id, place, prize) VALUES
(1, 1, '$400,000 + IEM Cologne Direct Invite'),
(1, 2, '$180,000'),
(1, 3, '$80,000'),
(1, 4, '$80,000'),
(2, 1, '$300,000'),
(2, 2, '$175,000'),
(2, 3, '$120,000');

-- 11. Tournament Participation (Final standings for completed tournament)
INSERT INTO tournament_participation (game_team_id, tournament_id, place) VALUES
(1, 1, 1), -- NAVI 1st
(2, 1, 2), -- Vitality 2nd
(3, 1, 3), -- FURIA 3rd
(4, 1, 4); -- Team Liquid 4th

-- 12. Sponsors
INSERT INTO "sponsor" (sponsor_name, budget, tournament_id) VALUES
('Intel', 500000.00, 1),
('Monster Energy', 250000.00, 1),
('Logitech G', 175000.50, 2),
('Secretlab', 120000.00, 2),
('Red Bull', 300000.00, 3);'''