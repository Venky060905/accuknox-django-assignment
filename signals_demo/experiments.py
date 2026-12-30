"""
One experiment per question.

Each function connects its receiver only while it runs (so the three proofs
cannot interfere with each other) and returns what it observed. The management
commands print these observations and tests.py asserts on them.
"""
import threading
import time
from contextlib import contextmanager

from django.db import connection, transaction
from django.db.models.signals import post_save

from .models import AuditLog, Order


@contextmanager
def connected(receiver):
    post_save.connect(receiver, sender=Order)
    try:
        yield
    finally:
        post_save.disconnect(receiver, sender=Order)


# ---------------------------------------------------------------- Question 1
def synchronous_experiment(delay=2.0):
    """A slow receiver: does the caller wait for it?"""
    events = []

    def slow_receiver(sender, instance, **kwargs):
        events.append("receiver started")
        time.sleep(delay)
        events.append("receiver finished")

    with connected(slow_receiver):
        events.append("caller: before save()")
        start = time.monotonic()
        Order.objects.create(name="q1")
        elapsed = time.monotonic() - start
        events.append("caller: after save()")

    return {"events": events, "elapsed": elapsed}


# ---------------------------------------------------------------- Question 2
def thread_experiment():
    """Compare the thread of the caller with the thread of the receiver."""
    caller_local = threading.local()

    def receiver(sender, instance, **kwargs):
        result["receiver_thread"] = threading.get_ident()
        # Thread-local data is visible only to the thread that set it.
        result["local_seen_by_receiver"] = getattr(caller_local, "value", None)

    def caller():
        caller_local.value = "set by caller"
        result["caller_thread"] = threading.get_ident()
        Order.objects.create(name="q2")

    observations = {}
    with connected(receiver):
        # Once from the current thread ...
        result = {}
        caller()
        observations["current thread"] = result

        # ... and once from a new thread: the receiver must follow the caller.
        result = {}
        errors = []

        def run_in_worker():
            try:
                caller()
            except Exception as exc:  # surface errors in the parent thread
                errors.append(exc)
            finally:
                connection.close()

        worker = threading.Thread(target=run_in_worker)
        worker.start()
        worker.join()
        if errors:
            raise errors[0]
        observations["worker thread"] = result

    return observations


# ---------------------------------------------------------------- Question 3
class Rollback(Exception):
    pass


def writing_receiver(seen):
    def receiver(sender, instance, **kwargs):
        seen["receiver_in_atomic_block"] = connection.in_atomic_block
        # The caller's uncommitted row is visible here: same connection.
        seen["receiver_sees_order"] = Order.objects.filter(pk=instance.pk).exists()
        AuditLog.objects.create(message=f"order {instance.pk} saved")

    return receiver


def counts():
    return {"orders": Order.objects.count(), "audit_logs": AuditLog.objects.count()}


def clear():
    Order.objects.all().delete()
    AuditLog.objects.all().delete()


def caller_rolls_back_experiment():
    """The caller fails AFTER the receiver has written. Does that write survive?"""
    clear()
    seen = {}
    with connected(writing_receiver(seen)):
        try:
            with transaction.atomic():
                Order.objects.create(name="q3")
                seen["inside_transaction"] = counts()
                raise Rollback
        except Rollback:
            pass
    seen["after_rollback"] = counts()
    return seen


def receiver_fails_experiment():
    """The receiver raises. Is the caller's write rolled back too?"""
    clear()

    def failing_receiver(sender, instance, **kwargs):
        raise Rollback

    with connected(failing_receiver):
        try:
            with transaction.atomic():
                Order.objects.create(name="q3")
        except Rollback:
            pass
    return counts()


def autocommit_experiment():
    """
    Caveat: with no atomic() around the caller (and Django's default
    autocommit), there is no transaction to share. The row is already committed
    when post_save fires, so a failing receiver cannot undo it.
    """
    clear()

    def failing_receiver(sender, instance, **kwargs):
        raise Rollback

    with connected(failing_receiver):
        try:
            Order.objects.create(name="q3")
        except Rollback:
            pass
    return counts()
