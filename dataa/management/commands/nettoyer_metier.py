import csv
from collections import defaultdict
from django.core.management.base import BaseCommand
import os

class Command(BaseCommand):
    help = "Supprime les doublons dans le fichier metier.txt basés sur le nom du PDF"

    def handle(self, *args, **kwargs):
        input_path = "metier.txt"  # adapte si besoin du chemin

        if not os.path.exists(input_path):
            self.stdout.write(self.style.ERROR(f"Fichier non trouvé : {input_path}"))
            return

        with open(input_path, newline='', encoding='utf-8') as infile:
            reader = csv.DictReader(infile, delimiter=';')
            lignes_uniques = []
            seen = set()
            doublons = []

            for row in reader:
                pdf_name = row['Nom du PDF']
                if pdf_name not in seen:
                    lignes_uniques.append(row)
                    seen.add(pdf_name)
                else:
                    doublons.append(pdf_name)

        if doublons:
            # Réécrire le fichier sans les doublons
            with open(input_path, 'w', newline='', encoding='utf-8') as outfile:
                writer = csv.DictWriter(outfile, fieldnames=['Trimestre', 'Date', 'Nom du PDF', 'Statut'], delimiter=';')
                writer.writeheader()
                writer.writerows(lignes_uniques)

            self.stdout.write(self.style.WARNING(f"{len(doublons)} doublon(s) supprimé(s) :"))
            for d in doublons:
                self.stdout.write(f"- {d}")
        else:
            self.stdout.write(self.style.SUCCESS("Aucun doublon trouvé dans le fichier."))
