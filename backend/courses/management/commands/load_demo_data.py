from django.core.management import BaseCommand, call_command


class Command(BaseCommand):
    help = "Load the idempotent course, pathway, and programme demonstration data."

    def handle(self, *args, **options):
        # Pathway/programme examples reference the canonical course created first.
        call_command("load_sample_course")
        call_command("load_phase4_samples")
        call_command("load_uol_bsc_specialisms")
        self.stdout.write(self.style.SUCCESS("MyLearning demonstration data is ready."))
