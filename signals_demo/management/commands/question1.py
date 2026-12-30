from django.core.management.base import BaseCommand

from signals_demo.experiments import clear, synchronous_experiment


class Command(BaseCommand):
    help = "Are signals synchronous or asynchronous by default?"

    def handle(self, *args, **options):
        result = synchronous_experiment()
        for event in result["events"]:
            self.stdout.write(event)
        self.stdout.write(f"save() took {result['elapsed']:.2f}s (receiver sleeps 2s)")
        self.stdout.write("Conclusion: SYNCHRONOUS. The caller waited for the receiver.")
        clear()
