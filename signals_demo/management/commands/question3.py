from django.core.management.base import BaseCommand

from signals_demo import experiments


class Command(BaseCommand):
    help = "Do signals run in the caller's database transaction?"

    def handle(self, *args, **options):
        self.stdout.write("A) Caller rolls back after the receiver wrote a row:")
        for key, value in experiments.caller_rolls_back_experiment().items():
            self.stdout.write(f"    {key}: {value}")
        self.stdout.write("B) Receiver raises inside the caller's atomic():")
        self.stdout.write(f"    after: {experiments.receiver_fails_experiment()}")
        self.stdout.write("C) Caveat, no atomic() around the caller (autocommit):")
        self.stdout.write(f"    after: {experiments.autocommit_experiment()}")
        self.stdout.write("Conclusion: SAME TRANSACTION as the caller, when the caller has one.")
        experiments.clear()
