from project_paths import LATEX_DIR
import csv
from functions.units import Q
from .runden import round3 as r3

LATEX_DIR.mkdir(parents=True, exist_ok=True)
FILE_PATH = LATEX_DIR / "var_py.csv"


def SaveVariableLatex(key, quantity):
    variables_dict = {}
    quantity = r3(quantity)
    # Sicherstellen, dass quantity eine pint.Quantity ist
    magnitude = f"{quantity.magnitude}".replace('.', ',')
    unit = format(quantity.units, '~')
    variables_dict[key] = (magnitude, unit)

    # Bestehende Eintraege lesen (ohne Kopfzeile)
    if FILE_PATH.exists():
        with open(FILE_PATH, 'r', encoding='utf-8', newline='') as file:
            reader = csv.reader(file, delimiter=';')
            rows = list(reader)

            # Ueberspringe Kopfzeile, falls vorhanden
            start = 1 if rows and rows[0] == ['key', 'magnitude', 'unit'] else 0
            for row in rows[start:]:
                if len(row) >= 3:
                    variables_dict[row[0]] = (row[1], row[2])

    # Aktualisierte Datei mit Kopfzeile schreiben
    with open(FILE_PATH, 'w', encoding='utf-8', newline='') as file:
        writer = csv.writer(file, delimiter=';')
        writer.writerow(['key', 'magnitude', 'unit'])  # Always write header
        for k, (m, u) in variables_dict.items():
            writer.writerow([k, m, u])


def SaveTextLaTeX(file_name: str, text: str):
    """
    Saves a text to a LaTeX file in the folder 'latex/additional_files'.

    Args:
        file_name (str): Filename without .tex extension.
        text (str): The text content to save.
    """
    LATEX_DIR.mkdir(parents=True, exist_ok=True)
    file_path = LATEX_DIR / f"{file_name}.tex"

    with open(file_path, 'w', encoding='utf-8') as file:
        file.write(text)


def ConvertUnitForSiunitx():
    """
    Converts units for LaTeX siunitx-compatible representation.
    """
    replacements = {
        'µm': r'\micro\meter',
        'N / mm ** 2': r'MPa',
        'ns * s / kg': r'\nano\second^{2}\per\kilo\gram',
        'mm ** 2': r'\milli\meter^{2}',
        'deg': r'\degree',
        '%': r'\percent'
    }

    # Zeilen aus der CSV-Datei lesen
    with open(FILE_PATH, 'r', encoding='utf-8', newline='') as file:
        reader = csv.reader(file, delimiter=';')
        rows = list(reader)

    # Die Einheitenspalte bearbeiten
    for row in rows:
        if len(row) >= 3:
            for k, v in replacements.items():
                if k in row[2]:
                    row[2] = row[2].replace(k, v)

    # Die aktualisierten Zeilen zurück in die CSV-Datei schreiben
    with open(FILE_PATH, 'w', encoding='utf-8', newline='') as file:
        writer = csv.writer(file, delimiter=';')
        writer.writerows(rows)