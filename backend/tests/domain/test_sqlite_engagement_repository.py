import asyncio

from app.domain.engagement import EngagementSnapshot
from app.domain.enums import EngagementStatus
from app.infrastructure.repositories.sqlite import SQLiteEngagementRepository


def test_sqlite_repository_recovers_snapshot_across_instances(tmp_path) -> None:
    async def scenario() -> None:
        database = tmp_path / "agency.db"
        first = SQLiteEngagementRepository(str(database))
        snapshot = EngagementSnapshot.create(
            "eng-persisted",
            "A persistent workflow assistant for small service businesses.",
        )
        snapshot.status = EngagementStatus.COMPLETED
        snapshot.last_event_id = 42
        await first.add(snapshot)
        first.close()

        reopened = SQLiteEngagementRepository(str(database))
        recovered = await reopened.get("eng-persisted")
        listed = await reopened.list()
        reopened.close()

        assert recovered is not None
        assert recovered.status == EngagementStatus.COMPLETED
        assert recovered.last_event_id == 42
        assert [item.id for item in listed] == ["eng-persisted"]

    asyncio.run(scenario())


def test_sqlite_repository_returns_copy_isolated_snapshots(tmp_path) -> None:
    async def scenario() -> None:
        repository = SQLiteEngagementRepository(str(tmp_path / "agency.db"))
        original = EngagementSnapshot.create(
            "eng-copy",
            "A scheduling workflow assistant for independent clinics.",
        )
        await repository.add(original)

        loaded = await repository.get("eng-copy")
        assert loaded is not None
        loaded.client = "Mutated without save"

        unchanged = await repository.get("eng-copy")
        assert unchanged is not None
        assert unchanged.client == "New engagement"

        await repository.save(loaded)
        persisted = await repository.get("eng-copy")
        assert persisted is not None
        assert persisted.client == "Mutated without save"
        repository.close()

    asyncio.run(scenario())
