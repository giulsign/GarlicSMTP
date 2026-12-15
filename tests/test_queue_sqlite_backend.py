# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.

from sqlcipher3 import dbapi2 as sqlite3
import pytest

from garlicsmtp.queue.factory import QueueFactory
from garlicsmtp.queue.sqlite import SQLiteQueueBackend
from datetime import UTC, datetime, timedelta
import threading

def test_sqlite_queue_persists_items(tmp_path, message, dek):

    db_path = tmp_path / "queue.db"

    backend = SQLiteQueueBackend(db_path, dek=dek)

    item = QueueFactory.create(message)

    backend.enqueue(item)

    assert backend.size() == 1

    restored = SQLiteQueueBackend(db_path, dek=dek)

    assert restored.size() == 1
    assert restored.peek().id == item.id


def test_sqlite_queue_ack_removes_item(tmp_path, message, dek):

    db_path = tmp_path / "queue.db"

    backend = SQLiteQueueBackend(db_path, dek=dek)

    item = QueueFactory.create(message)

    backend.enqueue(item)

    assert backend.size() == 1

    assert backend.ack(item) is True

    assert backend.size() == 0
    assert backend.peek() is None


def test_sqlite_queue_nack_keeps_item(tmp_path, message, dek):

    db_path = tmp_path / "queue.db"

    backend = SQLiteQueueBackend(db_path, dek=dek)

    item = QueueFactory.create(message)

    backend.enqueue(item)

    backend.nack(item)

    assert backend.size() == 1
    assert backend.peek().id == item.id


def test_sqlite_queue_empty(tmp_path, dek):

    db_path = tmp_path / "queue.db"

    backend = SQLiteQueueBackend(db_path, dek=dek)

    assert backend.empty() is True
    assert backend.size() == 0


def test_sqlite_backend_can_be_closed(tmp_path, dek):
    backend = SQLiteQueueBackend(
        tmp_path / "queue.db",
        dek=dek,
    )

    backend.close()

    with pytest.raises(
        sqlite3.ProgrammingError,
        match="closed",
    ):
        backend.connection.execute("SELECT 1")


def test_sqlite_queue_update_persists_changes(tmp_path, message, dek):

    db_path = tmp_path / "queue.db"

    backend = SQLiteQueueBackend(db_path, dek=dek)

    item = QueueFactory.create(message)

    backend.enqueue(item)

    item.attempts = 2
    item.next_retry = datetime(2026, 1, 1, tzinfo=UTC)
    item.last_error = "temporary failure"

    assert backend.update(item) is True

    restored = SQLiteQueueBackend(db_path, dek=dek)

    saved = restored.peek()

    assert saved.attempts == 2
    assert saved.next_retry == datetime(2026, 1, 1, tzinfo=UTC)
    assert saved.last_error == "temporary failure"


def test_sqlite_queue_can_enqueue_from_another_thread(
    tmp_path,
    message,
    dek,
):
    backend = SQLiteQueueBackend(
        tmp_path / "queue.db",
        dek=dek,
    )

    item = QueueFactory.create(message)
    errors = []

    def enqueue():
        try:
            backend.enqueue(item)
        except Exception as exc:
            errors.append(exc)

    thread = threading.Thread(
        target=enqueue,
    )

    thread.start()
    thread.join(timeout=2)

    assert thread.is_alive() is False
    assert errors == []
    assert backend.size() == 1


def test_sqlite_queue_peek_skips_not_ready_item(
    tmp_path,
    message,
    dek,
):
    backend = SQLiteQueueBackend(
        tmp_path / "queue.db",
        dek=dek,
    )

    first = QueueFactory.create(
        message
    )

    first.next_retry = (
        datetime.now(UTC)
        + timedelta(hours=1)
    )

    second = QueueFactory.create(
        message
    )

    second.next_retry = None

    backend.enqueue(first)
    backend.enqueue(second)

    item = backend.peek()

    assert item is not None
    assert item.id == second.id


def test_sqlite_queue_retry_pending_makes_suspended_items_ready(
    tmp_path,
    message,
    dek,
):
    backend = SQLiteQueueBackend(
        tmp_path / "queue.db",
        dek=dek,
    )

    suspended = QueueFactory.create(
        message
    )
    suspended.attempts = 8
    suspended.last_error = "TemporaryDeliveryError"
    suspended.next_retry = (
        datetime.now(UTC)
        + timedelta(hours=2)
    )

    ready = QueueFactory.create(
        message
    )
    ready.attempts = 1
    ready.last_error = None
    ready.next_retry = None

    backend.enqueue(suspended)
    backend.enqueue(ready)

    retried = backend.retry_pending()

    assert retried == 1

    item = backend.peek()

    assert item is not None
    assert item.id == suspended.id
    assert item.next_retry is None
    assert item.attempts == 8
    assert (
        item.last_error
        == "TemporaryDeliveryError"
    )


def test_sqlite_queue_wrong_dek_preserves_existing_item(
    tmp_path,
    message,
    dek,
):
    import pytest
    from sqlcipher3 import dbapi2 as sqlcipher

    database = tmp_path / "queue.db"
    item = QueueFactory.create(message)

    backend = SQLiteQueueBackend(
        database,
        dek=dek,
    )

    try:
        backend.enqueue(item)
        assert backend.size() == 1
    finally:
        backend.close()

    original_bytes = database.read_bytes()

    with pytest.raises(sqlcipher.DatabaseError):
        SQLiteQueueBackend(
            database,
            dek=bytes(reversed(range(32))),
        )

    assert database.read_bytes() == original_bytes

    restored_backend = SQLiteQueueBackend(
        database,
        dek=dek,
    )

    try:
        assert restored_backend.size() == 1

        restored = restored_backend.peek()

        assert restored is not None
        assert restored.id == item.id
    finally:
        restored_backend.close()


def test_sqlite_queue_recovers_after_duplicate_insert(
    tmp_path,
    message,
    dek,
):
    backend = SQLiteQueueBackend(
        tmp_path / "queue.db",
        dek=dek,
    )

    first = QueueFactory.create(message)
    second = QueueFactory.create(message)

    backend.enqueue(first)

    second.id = first.id

    with pytest.raises(sqlite3.IntegrityError):
        backend.enqueue(second)

    assert backend.size() == 1

    third = QueueFactory.create(message)
    backend.enqueue(third)

    assert backend.size() == 2

    backend.close()