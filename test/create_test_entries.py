from sqlalchemy.ext.asyncio import AsyncSession

from models import *

from datetime import date, datetime, timedelta, timezone

async def create_test_game(db: AsyncSession,
                           game_name: str = "Test Game",
                           game_genre: GameGenre = "other"
                           ):
    test_game = Game(
        game_name = game_name,
        game_genre = game_genre
    )

    db.add(test_game)
    await db.flush()
    await db.refresh(test_game)
    return test_game

async def create_test_team(db: AsyncSession,
                            team_name: str = "Test team",
                            country: CountryEnum = "Other"
                            ):
    test_team = Team(
        team_name = team_name,
        country = country
    )

    db.add(test_team)
    await db.flush()
    await db.refresh(test_team)
    return test_team

async def create_test_game_team(db: AsyncSession,
                                team_id: int,
                                game_id: int
                                ):
    test_game_team = GameTeam(
        team_id = team_id,
        game_id = game_id
    )
    db.add(test_game_team)
    await db.flush()
    await db.refresh(test_game_team)
    return test_game_team


async def create_admin_api_key(db:AsyncSession):
    api_key = ApiKey(rights="admin")
    db.add(api_key)
    await db.flush()
    await db.refresh(api_key)
    return str(api_key.api_key)

async def create_regular_api_key(db:AsyncSession):
    api_key = ApiKey(rights="regular")
    db.add(api_key)
    await db.flush()
    await db.refresh(api_key)
    return str(api_key.api_key)

async def create_test_player(db:AsyncSession,
                             nickname: str = "TestGuy",
                             first_name: str = "Moe",
                             last_name: str = "Lester",
                             country: CountryEnum = "Other",
                             date_of_birth: date = date(2001, 9, 11)
                             ):
    player = Player(
        nickname = nickname,
        first_name = first_name,
        last_name = last_name,
        country = country,
        date_of_birth = date_of_birth
    )
    db.add(player)
    await db.flush()
    await db.refresh(player)
    return player

async def create_test_team_player(db:AsyncSession,
                                  player_id: int,
                                  game_team_id: int,
                                  join_date: date = date(2012, 12, 12),
                                  leave_date: date | None = None,
                                  team_role: RoleEnum = "Player"):
    tp = TeamPlayer(
        player_id = player_id,
        game_team_id = game_team_id,
        join_date = join_date,
        leave_date = leave_date,
        team_role = team_role
    )
    db.add(tp)
    await db.flush()
    await db.refresh(tp)
    return tp
    

async def create_test_orginizer(
    db: AsyncSession,
    orginizer_name: str = "Test Orginizer",
):
    org = Orginizer(orginizer_name=orginizer_name)
    db.add(org)
    await db.flush()
    await db.refresh(org)
    return org


async def create_test_tournament(
    db: AsyncSession,
    game_id: int,
    orginizer_id: int,
    tournament_name: str = "Test Tournament",
    start_date: datetime | None = None,
    status: TournamentStatus = TournamentStatus.PLANNED,
):
    if start_date is None:
        start_date = datetime.now(timezone.utc) + timedelta(days=1)
    tournament = Tournament(
        game_id=game_id,
        orginizer_id=orginizer_id,
        tournament_name=tournament_name,
        start_date=start_date,
        status=status,
    )
    db.add(tournament)
    await db.flush()
    await db.refresh(tournament)
    return tournament


async def create_test_game_match(
    db: AsyncSession,
    tournament_id: int,
    status: MatchStatus = MatchStatus.PLANNED,
    match_date: datetime | None = None,
):
    if match_date is None:
        match_date = datetime.now(timezone.utc) + timedelta(days=1)
    match = GameMatch(
        tournament_id=tournament_id,
        status=status,
        match_date=match_date,
    )
    db.add(match)
    await db.flush()
    await db.refresh(match)
    return match


async def create_test_match_participant(
    db: AsyncSession,
    game_match_id: int,
    game_team_id: int,
    is_winner: bool | None = None,
):
    participant = MatchParticipant(
        game_match_id=game_match_id,
        game_team_id=game_team_id,
        is_winner=is_winner,
    )
    db.add(participant)
    await db.flush()
    await db.refresh(participant)
    return participant

async def create_test_sponsor(
    db:AsyncSession,
    sponsor_name:str = "Test Sponsor",
    budget:float = 100000.00,
    tournament_id:int = 1
):
    sponsor=Sponsor(
        sponsor_name=sponsor_name,
        budget=budget,
        tournament_id=tournament_id
    )
    db.add(sponsor)
    await db.flush()
    await db.refresh(sponsor)
    return sponsor