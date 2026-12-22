"""Console table rendering (no third-party dependencies)."""

from typing import List, Sequence


def format_table(columns: Sequence[str], rows: Sequence[Sequence]) -> str:
    """Render columns + rows as an aligned, boxed ASCII table.

    Numbers are right-aligned by width; every cell is stringified so
    Decimal/date objects from MySQL print cleanly.
    """
    headers = [str(c) for c in columns]
    body = [[_cell(r, i) for i in range(len(headers))] for r in rows]

    widths = [
        max(len(headers[i]), *([len(row[i]) for row in body] if body else [0]))
        for i in range(len(headers))
    ]

    def pad(cell: str, width: int) -> str:
        return cell.ljust(width)

    lines: List[str] = []
    sep = "+" + "+".join("-" * (w + 2) for w in widths) + "+"
    lines.append(sep)
    lines.append("| " + " | ".join(pad(headers[i], widths[i]) for i in range(len(headers))) + " |")
    if body:
        lines.append(sep)
        for row in body:
            lines.append("| " + " | ".join(pad(row[i], widths[i]) for i in range(len(headers))) + " |")
    lines.append(sep)
    return "\n".join(lines)


def _cell(row: Sequence, index: int) -> str:
    value = row[index]
    if value is None:
        return "-"
    if isinstance(value, bool):
        return "yes" if value else "no"
    return str(value)


def print_report(title: str, columns: Sequence[str], rows: Sequence[Sequence]) -> None:
    print(f"\n=== {title} ({len(rows)} row(s)) ===")
    if not rows:
        print("(no rows)")
        return
    print(format_table(columns, rows))
