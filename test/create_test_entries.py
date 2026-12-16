async def create_test_orginizer(
    db: AsyncSession,
    orginizer_name: str = "Test Orginizer",
):
    org = Orginizer(orginizer_name=orginizer_name)
    db.add(org)
    await db.flush()
    await db.refresh(org)
    return org
