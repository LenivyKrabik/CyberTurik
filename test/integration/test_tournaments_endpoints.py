async def test_financial_analytics(client: AsyncClient, db: AsyncSession):
    from decimal import Decimal
    from models.Sponsor import Sponsor

    # Створюємо власні ізольовані дані, незалежні від mock_data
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

    # Знаходимо саме наші тестові ігри за game_id
    by_game_id = {row["game_id"]: row for row in rows}
    assert game1.game_id in by_game_id
    assert game2.game_id in by_game_id

    r1 = by_game_id[game1.game_id]
    r2 = by_game_id[game2.game_id]

    assert r1["game_name"] == "Analytics Game Top"
    assert float(r1["total_sponsor_budget"]) == 10000000.00
    assert float(r1["avg_sponsorship_size"]) == 5000000.00
    assert r1["tournaments_count"] == 1
    assert r1["budget_rank"] < r2["budget_rank"]

    assert r2["game_name"] == "Analytics Game Second"
    assert float(r2["total_sponsor_budget"]) == 2000000.00
    assert float(r2["avg_sponsorship_size"]) == 2000000.00
    assert "market_share_percent" in r1 and float(r1["market_share_percent"]) > 0

    await db.rollback()
