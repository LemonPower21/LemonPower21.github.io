#!/usr/bin/env python3
"""
Rinomina tutti i file nella cartella dello script in:
foto_1<ext>, foto_2<ext>, ..., foto_N<ext>
"""

from __future__ import annotations

import argparse
from pathlib import Path
import uuid


def rename_files(folder: Path, dry_run: bool = False, include_hidden: bool = False) -> None:
    script_name = Path(__file__).resolve().name

    files = [
        p for p in folder.iterdir()
        if p.is_file()
        and p.name != script_name
        and (include_hidden or not p.name.startswith("."))
    ]

    # Ordine deterministico (alfabetico case-insensitive)
    files.sort(key=lambda p: p.name.lower())

    if not files:
        print("Nessun file da rinominare.")
        return

    # Passo 1: nomi temporanei per evitare collisioni (es. foto_2.jpg già esistente)
    temp_entries: list[tuple[Path, Path, str]] = []
    for index, src in enumerate(files, start=1):
        ext = src.suffix.lower()
        temp_name = f".__tmp_rename_{uuid.uuid4().hex}_{index}{ext}"
        temp_path = folder / temp_name
        final_path = folder / f"foto_{index}{ext}"

        if dry_run:
            print(f"[DRY-RUN] {src.name} -> {final_path.name}")
        else:
            src.rename(temp_path)
            temp_entries.append((temp_path, final_path, src.name))

    if dry_run:
        return

    # Passo 2: rinomina definitiva
    for temp_path, final_path, original_name in temp_entries:
        temp_path.rename(final_path)
        print(f"{original_name} -> {final_path.name}")

    print(f"Completato: {len(temp_entries)} file rinominati.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Rinomina i file della cartella in foto_n.")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Mostra cosa verrebbe rinominato senza modificare i file.",
    )
    parser.add_argument(
        "--include-hidden",
        action="store_true",
        help="Include anche i file nascosti (che iniziano con '.').",
    )
    args = parser.parse_args()

    folder = Path(__file__).resolve().parent
    rename_files(folder=folder, dry_run=args.dry_run, include_hidden=args.include_hidden)


if __name__ == "__main__":
    main()