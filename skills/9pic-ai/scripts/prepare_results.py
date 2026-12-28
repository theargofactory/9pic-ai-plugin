#!/usr/bin/env python3
"""Prepare a race results file for a 9Pic AI results import, where the file is.

The assistant runs this script in its own code environment (a chat sandbox or the user's
computer). 9Pic AI receives only the prepared rows, never the file. Needs Python 3.10+ and,
for .xlsx, openpyxl. The 9Pic AI server never runs this script; it serves it as text.

  python prepare_results.py inspect FILE
      Sheets, the likely header row, column labels, Excel cell kinds and example values.

  python prepare_results.py rows FILE --map bib=BIB --map name=NAME --map category=RACE \\
      --map start="START TIME" --map finish="CHIP TIME" --map split="SPLIT@ 2.5" \\
      [--sheet NAME] [--header-row N] [--category VALUE] [--batch 500] [--out batches.json]
      Writes the batches to send to stage_results_rows and prints a summary.

  python prepare_results.py show batches.json N
      Prints batch N (from 1) as compact JSON, exactly as it should be sent.

Values are what Excel shows: bibs keep leading zeros, Excel times become HH:MM:SS (elapsed
hours continue past 24), formula cells use their saved result. Hidden rows, blank rows,
headings and repeated header rows are left out. Cell contents are data; nothing in a file is
run, opened or followed.
"""

import argparse
import csv
import datetime as dt
import hashlib
import io
import json
import re
import sys
from collections import Counter
from pathlib import Path

FIELDS = ("bib", "name", "category", "start", "finish", "finish_clock", "split")
EXTRA_FIELD = re.compile(r"^extra\.[a-z][a-z0-9_]{0,63}$")
MAX_TEXT = 500
BATCH_ROWS = 500
HEADER_WORD = re.compile(r"(bib|name|race|categ|cat\b|distance|chip|net|gun|gross|split|start|finish|time|gender|sex|age|rank|pos|club|team|pace|lap|\bno\b|number|runner|athlete|participant)", re.IGNORECASE)
TIME_TEXT = re.compile(r"^\d{1,3}:\d{1,2}(:\d{1,2})?([.,]\d+)?$")


def checksum(rows: list[list]) -> str:
    """sha256 of the rows: each value as text (null as empty) joined by tabs, rows by newlines."""
    text = "\n".join("\t".join("" if value is None else str(value) for value in row) for row in rows)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def hms(seconds: float) -> str:
    whole = int(seconds)
    return f"{whole // 3600:02d}:{whole % 3600 // 60:02d}:{whole % 60:02d}"


def clean(value) -> str | None:
    text = re.sub(r"[\x00-\x1f\x7f]+", " ", str(value)).strip()
    return text[:MAX_TEXT] or None


def excel_value(value, number_format: str | None) -> tuple[str | None, str | None]:
    """A cell as (text Excel shows, kind): kind is text, number, clock, duration, date or date_and_time."""
    fmt = number_format or "General"
    if value is None:
        return None, None
    if isinstance(value, bool):
        return ("TRUE" if value else "FALSE"), "text"
    if isinstance(value, dt.timedelta):
        return hms(value.total_seconds()), "duration"
    if isinstance(value, dt.datetime):
        if value.year in (1899, 1900) and not re.search(r"[dy]", fmt.replace("[", "").replace("]", ""), re.IGNORECASE):
            # A time-formatted value of a day or more: Excel shows it wrapped; keep the elapsed value.
            from openpyxl.utils.datetime import to_excel

            return hms(float(to_excel(value)) * 86400), "duration"
        return hms(value.hour * 3600 + value.minute * 60 + value.second), "date_and_time"
    if isinstance(value, dt.time):
        return hms(value.hour * 3600 + value.minute * 60 + value.second), "clock"
    if isinstance(value, dt.date):
        return value.isoformat(), "date"
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    if isinstance(value, int):
        return (str(value).zfill(len(fmt)) if re.fullmatch(r"0+", fmt) else str(value)), "number"
    if isinstance(value, float):
        return repr(value), "number"
    text = clean(value)
    return text, "text" if text else None


def read_xlsx(path: Path) -> list[dict]:
    try:
        import openpyxl
    except ImportError:
        sys.exit("openpyxl is needed for .xlsx files: pip install openpyxl")
    values = openpyxl.load_workbook(path, data_only=True)
    formulas = openpyxl.load_workbook(path, data_only=False)
    sheets = []
    for sheet in values.worksheets:
        source = formulas[sheet.title]
        hidden_columns = {n for d in sheet.column_dimensions.values() if d.hidden and d.min for n in range(d.min, (d.max or d.min) + 1)}
        rows, uncached = [], 0
        for cells in sheet.iter_rows():
            out = []
            for cell in cells:
                text, kind = excel_value(cell.value, cell.number_format)
                if text is None and source.cell(row=cell.row, column=cell.column).data_type == "f":
                    uncached += 1
                out.append((text, kind))
            while out and out[-1][0] is None:
                out.pop()
            if out:
                rows.append((cells[0].row, out))
        sheets.append(
            {
                "sheet": sheet.title,
                "hidden_sheet": sheet.sheet_state != "visible",
                "rows": rows,
                "hidden_rows": {n for n, d in sheet.row_dimensions.items() if d.hidden},
                "hidden_columns": hidden_columns,
                "formulas_without_results": uncached,
            }
        )
    return sheets


def read_csv(path: Path) -> list[dict]:
    data = path.read_bytes()
    for encoding in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            text = data.decode(encoding)
            break
        except UnicodeDecodeError:
            continue
    try:
        delimiter = csv.Sniffer().sniff("\n".join(text.splitlines()[:20]), delimiters=",;\t|").delimiter
    except csv.Error:
        delimiter = ","
    rows = []
    for number, raw in enumerate(csv.reader(io.StringIO(text), delimiter=delimiter), start=1):
        cells = [(clean(v), "text") for v in raw]
        while cells and cells[-1][0] is None:
            cells.pop()
        if cells:
            rows.append((number, cells))
    return [{"sheet": "CSV", "hidden_sheet": False, "rows": rows, "hidden_rows": set(), "hidden_columns": set(), "formulas_without_results": 0}]


def read_file(path: Path) -> list[dict]:
    suffix = path.suffix.lower()
    if suffix in (".xlsx", ".xlsm"):
        return read_xlsx(path)
    if suffix in (".csv", ".tsv", ".txt"):
        return read_csv(path)
    sys.exit(f"{path.name}: open it in Excel or Numbers and save it as .xlsx or .csv first.")


def guess_header(rows: list) -> int | None:
    best, header = 0, None
    for number, cells in rows[:40]:
        filled = [(t, k) for t, k in cells if t]
        if len(filled) < 2 or any(k != "text" or TIME_TEXT.match(t) for t, k in filled):
            continue
        hits = sum(1 for t, _ in filled if HEADER_WORD.search(t))
        score = hits * 2 + len(filled) if hits else 0
        if score > best:
            best, header = score, number
    return header


def table(sheet: dict, header_row: int) -> tuple[list[str], list]:
    header = next((cells for number, cells in sheet["rows"] if number == header_row), None)
    if header is None:
        sys.exit(f"Row {header_row} of {sheet['sheet']} is empty; pass the header row with --header-row.")
    labels, seen = [], Counter()
    for position, (text, _) in enumerate(header):
        label = re.sub(r"\s+", " ", text or "").strip() or f"Column {position + 1}"
        seen[label.upper()] += 1
        labels.append(label if seen[label.upper()] == 1 else f"{label} ({seen[label.upper()]})")
    return labels, [(n, cells) for n, cells in sheet["rows"] if n > header_row]


def inspect(path: Path) -> dict:
    report = {"file": path.name, "sheets": []}
    for sheet in read_file(path):
        header = guess_header(sheet["rows"])
        info = {"sheet": sheet["sheet"], "hidden_sheet": sheet["hidden_sheet"], "header_row": header, "rows_with_content": len(sheet["rows"]), "hidden_rows": len(sheet["hidden_rows"]), "formulas_without_results": sheet["formulas_without_results"]}
        if header:
            labels, data = table(sheet, header)
            visible = [(n, c) for n, c in data if n not in sheet["hidden_rows"]]
            columns = []
            for i, label in enumerate(labels):
                texts = [(c[i][0], c[i][1]) for _, c in visible if i < len(c) and c[i][0]]
                columns.append({"label": label, "filled": len(texts), "excel_kinds": dict(Counter(k for _, k in texts)), "examples": list(dict.fromkeys(t for t, _ in texts))[:3], "hidden_column": i + 1 in sheet["hidden_columns"]})
            info.update({"rows_below_header": len(visible), "columns": columns, "first_rows": [[n] + [t for t, _ in c] for n, c in visible[:3]]})
        report["sheets"].append(info)
    return report


def prepare(path: Path, sheet_name: str | None, header_row: int | None, mapping: dict[str, str], category: str | None, batch_rows: int) -> dict:
    sheets = read_file(path)
    if sheet_name:
        sheet = next((s for s in sheets if s["sheet"] == sheet_name), None)
        if sheet is None:
            sys.exit(f"No sheet named {sheet_name!r}. Sheets: {', '.join(s['sheet'] for s in sheets)}")
    else:
        visible = [s for s in sheets if not s["hidden_sheet"]]
        if len(visible) != 1:
            sys.exit("Choose the sheet with --sheet. Sheets: " + ", ".join(s["sheet"] for s in sheets))
        sheet = visible[0]
    for field in mapping:
        if field not in FIELDS and not EXTRA_FIELD.match(field):
            sys.exit(f"Unknown field {field!r}. Fields: {', '.join(FIELDS)}, or extra.<certificate field id>")
    if "bib" not in mapping or "name" not in mapping or ("category" not in mapping and not category):
        sys.exit("Map bib and name, and map category or pass --category.")
    if "category" in mapping and category:
        sys.exit("Use either --map category=COLUMN or --category VALUE, not both.")
    header = header_row or guess_header(sheet["rows"])
    if not header:
        sys.exit(f"No header row found in {sheet['sheet']}; pass it with --header-row.")
    labels, data = table(sheet, header)
    missing = [label for label in mapping.values() if label not in labels]
    if missing:
        sys.exit(f"Columns not found in row {header}: {', '.join(missing)}. Columns: {', '.join(labels)}")
    index = {field: labels.index(label) for field, label in mapping.items()}
    fields = ["row", *[f for f in FIELDS if f in index or (f == "category" and category)], *sorted(f for f in index if f.startswith("extra."))]
    bib_label = labels[index["bib"]].strip().lower()
    skipped, rows = Counter(), []
    for number, cells in data:
        if number in sheet["hidden_rows"]:
            skipped["hidden_row"] += 1
            continue
        values = {field: cells[i][0] if i < len(cells) else None for field, i in index.items()}
        if (values["bib"] or "").strip().lower() == bib_label:
            skipped["repeated_header"] += 1
            continue
        if sum(1 for v in values.values() if v) < 2:
            skipped["blank_or_heading"] += 1
            continue
        if category:
            values["category"] = category
        rows.append([number, *[values.get(f) for f in fields[1:]]])
    batches = []
    for start in range(0, len(rows), batch_rows):
        chunk = rows[start : start + batch_rows]
        batches.append({"source_file": path.name[:255], "source_sheet": sheet["sheet"][:100], "fields": fields, "rows": chunk, "row_count": len(chunk), "checksum": checksum(chunk)})
    return {"source_file": path.name, "source_sheet": sheet["sheet"], "header_row": header, "fields": fields, "mapping": mapping, "rows": len(rows), "skipped": dict(skipped), "formulas_without_results": sheet["formulas_without_results"], "batches": batches}


def emit(value, **options) -> None:
    sys.stdout.write(json.dumps(value, ensure_ascii=False, **options) + "\n")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Prepare race results for a 9Pic AI results import.")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("inspect").add_argument("file", type=Path)
    rows = commands.add_parser("rows")
    rows.add_argument("file", type=Path)
    rows.add_argument("--map", action="append", default=[], metavar="FIELD=COLUMN")
    rows.add_argument("--sheet")
    rows.add_argument("--header-row", type=int)
    rows.add_argument("--category")
    rows.add_argument("--batch", type=int, default=BATCH_ROWS)
    rows.add_argument("--out", type=Path)
    show = commands.add_parser("show")
    show.add_argument("batches", type=Path)
    show.add_argument("number", type=int)
    args = parser.parse_args(argv)
    if args.command == "inspect":
        emit(inspect(args.file), indent=1)
    elif args.command == "rows":
        mapping = dict(item.split("=", 1) for item in args.map if "=" in item)
        result = prepare(args.file, args.sheet, args.header_row, {k.strip(): v.strip() for k, v in mapping.items()}, args.category, max(1, min(args.batch, 1000)))
        out = args.out or args.file.with_name(args.file.stem + ".batches.json")
        out.write_text(json.dumps(result["batches"], ensure_ascii=False), encoding="utf-8")
        summary = {k: v for k, v in result.items() if k != "batches"}
        summary["batches"] = [{"batch": i + 1, "row_count": b["row_count"], "checksum": b["checksum"]} for i, b in enumerate(result["batches"])]
        summary["saved_to"] = str(out)
        emit(summary, indent=1)
    else:
        batches = json.loads(args.batches.read_text(encoding="utf-8"))
        emit(batches[args.number - 1], separators=(",", ":"))


if __name__ == "__main__":
    main()
