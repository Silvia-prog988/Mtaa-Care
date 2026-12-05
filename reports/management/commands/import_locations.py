
import csv
from pathlib import Path

from django.core.management.base import BaseCommand
from django.db import transaction

from reports.models import County, Constituency, Ward


class Command(BaseCommand):
    help = "Import Kenya counties, constituencies and wards"

    @transaction.atomic
    def handle(self, *args, **options):
        data_folder = Path(__file__).resolve().parents[2] / "data"

        counties_file = data_folder / "counties.csv"
        constituencies_file = data_folder / "constituencies.csv"
        wards_file = data_folder / "wards.csv"

        for file_path in [counties_file, constituencies_file, wards_file]:
            if not file_path.exists():
                raise FileNotFoundError(f"Missing file: {file_path}")

        counties = {}

        with open(counties_file, encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)

            for row in reader:
                county, created = County.objects.get_or_create(
                    name=row["name"].strip()
                )
                counties[row["code"].strip()] = county

        self.stdout.write(
            self.style.SUCCESS(f"Counties processed: {len(counties)}")
        )

        constituencies = {}

        with open(constituencies_file, encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)

            for row in reader:
                county_code = row["county_code"].strip()
                county = counties.get(county_code)

                if not county:
                    self.stdout.write(
                        self.style.WARNING(
                            f"County not found: {row['county_name']}"
                        )
                    )
                    continue

                constituency, created = Constituency.objects.get_or_create(
                    county=county,
                    name=row["name"].strip()
                )

                constituencies[(county_code, row["code"].strip())] = constituency

        self.stdout.write(
            self.style.SUCCESS(
                f"Constituencies processed: {len(constituencies)}"
            )
        )

        wards_processed = 0

        with open(wards_file, encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)

            for row in reader:
                county_code = row["county_code"].strip()
                constituency_code = row["constituency_code"].strip()

                constituency = constituencies.get(
                    (county_code, constituency_code)
                )

                if not constituency:
                    self.stdout.write(
                        self.style.WARNING(
                            f"Constituency not found: {row['constituency_name']}"
                        )
                    )
                    continue

                Ward.objects.get_or_create(
                    constituency=constituency,
                    name=row["name"].strip()
                )

                wards_processed += 1

        self.stdout.write(
            self.style.SUCCESS(f"Wards processed: {wards_processed}")
        )

        self.stdout.write(
            self.style.SUCCESS("Kenya location import completed!")
        )
