from datetime import datetime, timedelta, timezone
from decimal import Decimal

from httpx import AsyncClient
from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession

from models.Sponsor import Sponsor
from models.Tournament import Tournament, TournamentStatus
from test.create_test_entries import create_test_game, create_test_orginizer


async def test_financial_analytics(client: AsyncClient, db: AsyncSession):
    # Очищаємо існуючі турніри (спонсори/призи/учасники видаляються каскадом),
    # щоб тест не залежав від mock_data або стану БД
    await db.execute(delete(Tournament))
    await db.flush()

    game1 = await create_test_game(db, "Analytics Game Top", "FPS")
    game2 = await create_test_game(db, "Analytics Game Second", "MOBA")
    org = await create_test_orginizer(db, "Analytics Org")

    t1 = Tournament(
        game_id=game1.game_id,
        orginizer_id=org.orginizer_id,
        tournament_name="Analytics Cup 1",
        start_date=datetime.now(timezone.utc) - timedelta(days=5),
        status=TournamentStatus.DONE,
    )
    t2 = Tournament(
        game_id=game2.game_id,
        orginizer_id=org.orginizer_id,
        tournament_name="Analytics Cup 2",
        start_date=datetime.now(timezone.utc) - timedelta(days=2),
        status=TournamentStatus.HAPPENING,
    )
    db.add_all([t1, t2])
    await db.flush()

    db.add_all(
        [
            Sponsor(
                tournament_id=t1.tournament_id,
                sponsor_name="Big Sponsor A",
                budget=Decimal("6000000.00"),
            ),
            Sponsor(
                tournament_id=t1.tournament_id,
                sponsor_name="Big Sponsor B",
                budget=Decimal("4000000.00"),
            ),
            Sponsor(
                tournament_id=t2.tournament_id,
                sponsor_name="Mid Sponsor",
                budget=Decimal("2000000.00"),
            ),
        ]
    )
    await db.flush()

    response = await client.get("/analytics/tournaments/financial")
    assert response.status_code == 200
    rows = response.json()

    assert len(rows) == 2

    r1, r2 = rows[0], rows[1]

    assert r1["game_id"] == game1.game_id
    assert r1["game_name"] == "Analytics Game Top"
    assert float(r1["total_sponsor_budget"]) == 10000000.00
    assert float(r1["avg_sponsorship_size"]) == 5000000.00
    assert r1["tournaments_count"] == 1
    assert r1["budget_rank"] == 1
    assert float(r1["market_share_percent"]) == 83.33

    assert r2["game_id"] == game2.game_id
    assert r2["game_name"] == "Analytics Game Second"
    assert float(r2["total_sponsor_budget"]) == 2000000.00
    assert float(r2["avg_sponsorship_size"]) == 2000000.00
    assert r2["budget_rank"] == 2
    assert float(r2["market_share_percent"]) == 16.67

    await db.rollback()
