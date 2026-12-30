from django.core.management.base import BaseCommand

from rectangle.rectangle import Rectangle


class Command(BaseCommand):
    help = "Iterate over a Rectangle."

    def add_arguments(self, parser):
        parser.add_argument("length", type=int, nargs="?", default=10)
        parser.add_argument("width", type=int, nargs="?", default=5)

    def handle(self, *args, **options):
        for item in Rectangle(options["length"], options["width"]):
            self.stdout.write(str(item))
