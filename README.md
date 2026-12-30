# Accuknox Django Trainee Assignment

Django signals (Questions 1-3) and a custom iterable `Rectangle` class.

## Setup

```
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # macOS / Linux
pip install -r requirements.txt
python manage.py migrate
```

## Run

```
python manage.py question1
python manage.py question2
python manage.py question3
python manage.py rectangle 10 5
python manage.py test
```

All experiment code is in [signals_demo/experiments.py](signals_demo/experiments.py);
the assertions are in [signals_demo/tests.py](signals_demo/tests.py).

## Run in a browser

```
python manage.py runserver
```

Open http://127.0.0.1:8000/. Each page runs its experiment live.

## Question 1: Synchronous or asynchronous by default?

**Synchronous.** `send()` calls each receiver one after another and returns only
after they have all finished.

```python
def slow_receiver(sender, instance, **kwargs):
    events.append("receiver started")
    time.sleep(2)
    events.append("receiver finished")

post_save.connect(slow_receiver, sender=Order)
events.append("caller: before save()")
Order.objects.create(name="q1")
events.append("caller: after save()")
```

Proof: the order is always `before save`, `receiver started`,
`receiver finished`, `after save`, and `save()` takes at least 2 seconds. An
asynchronous signal would let `after save` appear before `receiver finished`.

## Question 2: Same thread as the caller?

**Yes.**

```python
caller_local = threading.local()

def receiver(sender, instance, **kwargs):
    print(threading.get_ident(), getattr(caller_local, "value", None))

post_save.connect(receiver, sender=Order)
caller_local.value = "set by caller"
print(threading.get_ident())
Order.objects.create(name="q2")
```

Proof: both thread ids match, and the receiver can read the caller's
thread-local value, which no other thread could. It holds when the caller is a
newly started thread too.

## Question 3: Same database transaction as the caller?

**Yes.** A receiver uses the same database connection as the caller, so if the
caller is inside a transaction, the receiver is inside it as well.

```python
def receiver(sender, instance, **kwargs):
    AuditLog.objects.create(message="saved")

post_save.connect(receiver, sender=Order)
try:
    with transaction.atomic():
        Order.objects.create(name="q3")   # receiver writes an AuditLog
        raise Rollback
except Rollback:
    pass

assert Order.objects.count() == 0
assert AuditLog.objects.count() == 0      # receiver's write was rolled back too
```

The reverse also holds: an exception raised in the receiver rolls back the
caller's row.

**Caveat:** signals do not create a transaction. Without `atomic()` (or
`ATOMIC_REQUESTS`), Django runs in autocommit mode, so for a simple model like
`Order` the row is already committed when `post_save` fires and a failing
receiver does not undo it. To run code only after a successful commit, use
`transaction.on_commit()`.

## Custom class: Rectangle

[rectangle/rectangle.py](rectangle/rectangle.py)

```python
class Rectangle:
    def __init__(self, length: int, width: int):
        self.length = length
        self.width = width

    def __iter__(self):
        yield {"length": self.length}
        yield {"width": self.width}
```

```
>>> list(Rectangle(10, 5))
[{'length': 10}, {'width': 5}]
```
