# EDW_AGENT_CATALOG -> EDW_CATALOG, the table Data Readiness reads.
#
# Why not get_dataframe + write_with_schema: pandas decides the output types. A text column that is
# empty in every row comes back float64 and Snowflake creates it as FLOAT (DR_STRUCTURE shows
# PROD_GLOSSARY_DESCRIPTION, DEV_SF_COLUMN_COMMENT, DOC_PII_FLAG and others as FLOAT), and codes such
# as "0001" can lose their leading zeros. This recipe streams rows twice and never loads the table into
# memory: pass 1 decides each column's type from every row, pass 2 writes.
#
# Type rules: a type the input schema declares other than string is kept. Otherwise, over all
# non-blank values: all whole numbers without leading zeros -> bigint; all numbers -> double;
# anything else, or no values at all -> string.
import math
import re
from decimal import Decimal

import dataiku

INPUT_DATASET = "EDW_AGENT_CATALOG"
OUTPUT_DATASET = "EDW_CATALOG"

_INT = re.compile(r"^-?(0|[1-9][0-9]*)$")
_NUM = re.compile(r"^-?([0-9]+\.?[0-9]*|\.[0-9]+)([eE][-+]?[0-9]+)?$")
_KEEP = {"tinyint", "smallint", "int", "bigint", "float", "double", "boolean", "date"}


def _blank(v):
    return v is None or (isinstance(v, float) and math.isnan(v)) or (isinstance(v, str) and not v.strip())


def _kind(v):
    """'int', 'num' or 'text' for one non-blank value."""
    if isinstance(v, bool):
        return "text"
    if isinstance(v, int):
        return "int"
    if isinstance(v, (float, Decimal)):
        return "int" if float(v).is_integer() else "num"
    s = str(v).strip()
    if re.match(r"^-?0[0-9]", s):    # a code such as 0001 keeps its zeros
        return "text"
    if _INT.match(s):
        return "int"
    return "num" if _NUM.match(s) else "text"


def _to_text(v):
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return v if isinstance(v, str) else str(v)


def _convert(v, typ):
    if _blank(v):
        return None if typ != "string" or not isinstance(v, str) else v
    if typ == "bigint":
        return int(float(v)) if not isinstance(v, int) else v
    if typ == "double":
        return float(v)
    if typ == "string":
        return _to_text(v)
    return v


src = dataiku.Dataset(INPUT_DATASET)
schema = src.read_schema()
names = [c["name"] for c in schema]

# Pass 1: what each column holds across every row.
seen = [set() for _ in names]
rows_in = 0
for row in src.iter_tuples(columns=names):
    rows_in += 1
    for i, v in enumerate(row):
        if "text" not in seen[i] and not _blank(v):   # once text is seen the column is string
            seen[i].add(_kind(v))

types = []
for col, kinds in zip(schema, seen):
    declared = (col.get("type") or "string").lower()
    if declared in _KEEP:
        types.append(declared)
    elif not kinds or "text" in kinds:
        types.append("string")
    elif kinds == {"int"}:
        types.append("bigint")
    else:
        types.append("double")

# Pass 2: write with the decided types.
out = dataiku.Dataset(OUTPUT_DATASET)
out.write_schema([{"name": n, "type": t} for n, t in zip(names, types)])
rows_out = 0
with out.get_writer() as w:
    for row in src.iter_tuples(columns=names):
        w.write_tuple([_convert(v, t) for v, t in zip(row, types)])
        rows_out += 1

counts = {t: types.count(t) for t in sorted(set(types))}
print("EDW_CATALOG: %d rows in, %d written; column types %s" % (rows_in, rows_out, counts))
print("non-string columns: %s" % ", ".join("%s=%s" % (n, t) for n, t in zip(names, types) if t != "string"))
