--Enums
CREATE TYPE country_enum AS ENUM (
  	'USA',
  	'China',
  	'Ukraine',
  	'Sweden',
  	'Brazil',
  	'Other'
);

CREATE TYPE role_enum AS ENUM (
  	'Captain',
  	'Player'
);

CREATE TYPE game_genre AS ENUM (
	'FPS',
	'strategy',
	'RTS',
	'card game',
	'MOBA',
	'other'
);

CREATE TYPE tournament_status AS ENUM (
	'planned',
	'in works',
	'happening',
	'done',
	'cancelled'
);

CREATE TYPE match_status AS ENUM (
	'planned',
	'in progress',
	'finished',
	'cancelled'
);





-- Tables
CREATE TABLE game (
	game_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
	game_name TEXT NOT NULL,
	game_genre game_genre DEFAULT 'other' NOT NULL,

	CONSTRAINT uq_game_name UNIQUE (game_name)
);

CREATE TABLE orginizer (
	orginizer_id INT GENERATED ALWAYS AS IDENTITY  PRIMARY KEY,
	orginizer_name TEXT NOT NULL,

	CONSTRAINT uq_orginizer_name UNIQUE (orginizer_name)
);

CREATE TABLE player(
	player_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
	nickname TEXT NOT NULL UNIQUE,
	first_name TEXT NOT NULL,
	last_name TEXT NOT NULL,
	country country_enum NOT NULL,
	date_of_birth DATE NOT NULL,

	CONSTRAINT uq_nickname UNIQUE (nickname)
);

CREATE TABLE team (
	team_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
	team_name TEXT NOT NULL,
	country country_enum NOT NULL,

	CONSTRAINT uq_team_name UNIQUE (team_name)
);

CREATE TABLE game_team(
  	game_team_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  	game_id INT NOT NULL,
  	team_id INT NOT NULL,

	--Game connection
	CONSTRAINT fk_game_id
		FOREIGN KEY (game_id)
		REFERENCES game (game_id)
		ON DELETE RESTRICT
		ON UPDATE CASCADE,
	--Team connection
	CONSTRAINT fk_team_id
		FOREIGN KEY (team_id)
		REFERENCES team (team_id)
		ON DELETE RESTRICT
		ON UPDATE CASCADE
);

CREATE TABLE team_player(
  	player_id INT NOT NULL,
  	game_team_id INT NOT NULL,
  	join_date DATE NOT NULL,
  	leave_date DATE,
  	team_role role_enum NOT NULL,

	CONSTRAINT pk_team_player
	PRIMARY KEY (player_id, game_team_id, join_date),

    CONSTRAINT chk_leave_time_after_join CHECK (leave_date>=join_date),
	CONSTRAINT uq_no_double_participation UNIQUE NULLS NOT DISTINCT (player_id, game_team_id, leave_date),
	--Player connection
	CONSTRAINT fk_player_id
		FOREIGN KEY (player_id)
		REFERENCES player (player_id)
		ON DELETE RESTRICT
		ON UPDATE CASCADE,
	--Game_team connection
	CONSTRAINT fk_game_team_id
		FOREIGN KEY (game_team_id)
		REFERENCES game_team (game_team_id)
		ON DELETE RESTRICT
		ON UPDATE CASCADE
);

CREATE TABLE tournament (
	tournament_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
	game_id INT NOT NULL,
	orginizer_id INT NOT NULL,
	tournament_name TEXT NOT NULL,
	start_date TIMESTAMPTZ NOT NULL,
	status tournament_status DEFAULT 'planned' NOT NULL,

	--Game connection
	CONSTRAINT fk_game
		FOREIGN KEY (game_id)
		REFERENCES game (game_id)
		ON DELETE RESTRICT
		ON UPDATE CASCADE,
	--Orginizer connection
	CONSTRAINT fk_orginizer
		FOREIGN KEY (orginizer_id)
		REFERENCES orginizer (orginizer_id)
		ON DELETE RESTRICT
		ON UPDATE CASCADE
);

CREATE TABLE game_match (
	game_match_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
	tournament_id INT NOT NULL,
	status match_status DEFAULT 'planned' NOT NULL,
	match_date TIMESTAMPTZ NOT NULL,

	--Tournament connection
	CONSTRAINT fk_tournament
		FOREIGN KEY (tournament_id)
		REFERENCES tournament (tournament_id)
		ON DELETE CASCADE
		ON UPDATE CASCADE
);

CREATE TABLE match_participant (
	game_match_id INT NOT NULL,
	game_team_id INT NOT NULL,
	is_winner BOOLEAN DEFAULT NULL,

	--Primary key
	CONSTRAINT pk_game_match_game_team
		PRIMARY KEY (game_match_id, game_team_id),
	--Game match connection
	CONSTRAINT fk_game_match
		FOREIGN KEY (game_match_id)
		REFERENCES game_match (game_match_id)
		ON DELETE CASCADE
		ON UPDATE CASCADE,

	--Game team connection
	CONSTRAINT fk_game_team
		FOREIGN KEY (game_team_id)
		REFERENCES game_team (game_team_id)
		ON DELETE RESTRICT
		ON UPDATE CASCADE,

	--Makes sure no team participates twice in one match
	CONSTRAINT uq_match_game_team UNIQUE (game_match_id, game_team_id)
);

CREATE TABLE prize(
	tournament_id INT NOT NULL,
	place INT NOT NULL,
	prize TEXT NOT NULL,

	CONSTRAINT pk
	PRIMARY KEY (tournament_id, place),

	CONSTRAINT fk_tournament_id
	FOREIGN KEY (tournament_id)
		REFERENCES tournament (tournament_id)
		ON DELETE CASCADE
		ON UPDATE CASCADE,

	CONSTRAINT positive_place CHECK (place > 0)
);

CREATE TABLE tournament_participation(
	game_team_id INT,
	tournament_id INT,
	place INT,

	CONSTRAINT pk_tournament_participation
	PRIMARY KEY (tournament_id, game_team_id),

	CONSTRAINT fk_tournament_id
	FOREIGN KEY (tournament_id)
		REFERENCES tournament (tournament_id)
		ON DELETE CASCADE
		ON UPDATE CASCADE,

	CONSTRAINT fk_game_team_id
	FOREIGN KEY (game_team_id)
		REFERENCES game_team (game_team_id)
		ON DELETE RESTRICT
		ON UPDATE CASCADE
);

CREATE TABLE "sponsor" (
    sponsor_id SERIAL NOT NULL,
    sponsor_name VARCHAR(100) NOT NULL,
    budget DECIMAL(12,2),
    tournament_id INTEGER NOT NULL,

    CONSTRAINT pk_sponsor PRIMARY KEY (sponsor_id),

    CONSTRAINT fk_tournament_id
    FOREIGN KEY (tournament_id)
    REFERENCES tournament (tournament_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);


CREATE INDEX idx_player_nickname
ON player (nickname);

CREATE INDEX idx_tournament_name
ON tournament (tournament_name);

CREATE INDEX idx_tournament_participation
ON tournament_participation (game_team_id, tournament_id);
