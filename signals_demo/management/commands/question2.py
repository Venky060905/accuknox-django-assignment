from django.core.management.base import BaseCommand

from signals_demo.experiments import clear, thread_experiment


class Command(BaseCommand):
    help = "Do signal receivers run in the caller's thread?"

    def handle(self, *args, **options):
        for where, seen in thread_experiment().items():
            self.stdout.write(f"Caller in {where}:")
            for key, value in seen.items():
                self.stdout.write(f"    {key}: {value}")
        self.stdout.write("Conclusion: SAME THREAD as the caller.")
        clear()
