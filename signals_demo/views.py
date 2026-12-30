"""Browser versions of the demos. Every page load runs the experiment live."""
import threading

from django.http import HttpResponse, HttpResponseBadRequest
from django.utils.html import format_html

from rectangle.rectangle import Rectangle

from . import experiments

# The experiments connect receivers and clear the demo tables, so run one at a time.
_lock = threading.Lock()


def page(title, output, conclusion=""):
    return HttpResponse(
        format_html(
            "<!doctype html><html lang='en'><head><meta charset='utf-8'><title>{0}</title>"
            "<style>body{{font-family:sans-serif;max-width:46rem;margin:2rem auto;padding:0 1rem}}"
            "pre{{background:#f4f4f4;padding:1rem;overflow:auto}}</style></head>"
            "<body><p><a href='/'>Home</a></p><h1>{0}</h1><pre>{1}</pre>"
            "<p><strong>{2}</strong></p></body></html>",
            title,
            "\n".join(output),
            conclusion,
        )
    )


def home(request):
    return HttpResponse(
        "<!doctype html><html lang='en'><head><meta charset='utf-8'>"
        "<title>Accuknox Django assignment</title></head>"
        "<body style='font-family:sans-serif;max-width:46rem;margin:2rem auto;padding:0 1rem'>"
        "<h1>Accuknox Django Trainee Assignment</h1><ul>"
        "<li><a href='/question1/'>Question 1: synchronous or asynchronous?</a></li>"
        "<li><a href='/question2/'>Question 2: same thread as the caller?</a></li>"
        "<li><a href='/question3/'>Question 3: same database transaction?</a></li>"
        "<li><a href='/rectangle/?length=10&amp;width=5'>Rectangle class</a></li>"
        "</ul></body></html>"
    )


def question1(request):
    with _lock:
        result = experiments.synchronous_experiment()
        experiments.clear()
    output = result["events"] + [f"save() took {result['elapsed']:.2f}s (receiver sleeps 2s)"]
    return page("Question 1", output, "SYNCHRONOUS: the caller waited for the receiver.")


def question2(request):
    with _lock:
        observations = experiments.thread_experiment()
        experiments.clear()
    output = []
    for where, seen in observations.items():
        output.append(f"Caller in {where}:")
        output.extend(f"    {key}: {value}" for key, value in seen.items())
    return page("Question 2", output, "SAME THREAD as the caller.")


def question3(request):
    with _lock:
        rolled_back = experiments.caller_rolls_back_experiment()
        receiver_fails = experiments.receiver_fails_experiment()
        autocommit = experiments.autocommit_experiment()
        experiments.clear()
    output = ["A) Caller rolls back after the receiver wrote a row:"]
    output.extend(f"    {key}: {value}" for key, value in rolled_back.items())
    output += [
        "B) Receiver raises inside the caller's atomic():",
        f"    after: {receiver_fails}",
        "C) Caveat, no atomic() around the caller (autocommit):",
        f"    after: {autocommit}",
    ]
    return page("Question 3", output, "SAME TRANSACTION as the caller, when the caller has one.")


def rectangle(request):
    try:
        length = int(request.GET.get("length", 10))
        width = int(request.GET.get("width", 5))
    except ValueError:
        return HttpResponseBadRequest("length and width must be integers")
    output = [str(item) for item in Rectangle(length, width)]
    return page(f"Rectangle({length}, {width})", output)
