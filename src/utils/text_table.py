"""Aligned text tables for the downloaded files."""

import math
from collections.abc import Iterable, Sequence

# Columns end on multiples of 8 characters, so they line up whether the
# editor shows a TAB as 2, 4 or 8 spaces
TAB_STOP = 8


def format_table(header: Sequence[str], rows: Iterable[Sequence[str]]) -> str:
    """
    Text table with right-aligned columns, separated by TAB.

    Every cell is padded with spaces to the same width, so the header and
    the values line up like a table in a text editor, while spreadsheets
    and NumPy still split the columns at each TAB.
    """
    all_rows = [list(header), *(list(row) for row in rows)]
    longest = max(len(cell) for row in all_rows for cell in row)
    # Width + the TAB reaches the next multiple of TAB_STOP
    width = math.ceil((longest + 1) / TAB_STOP) * TAB_STOP - 1
    return "".join(
        "\t".join(cell.rjust(width) for cell in row) + "\n" for row in all_rows
    )
