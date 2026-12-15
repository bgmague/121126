# -*- coding: utf-8 -*-
# Recipe 0: edw_all_cells -> EDW_RAW (valid cells) + EDW_RAW_REJECTS (failed cells, with reasons).
# Chunked so the extract is never loaded whole. The trainer reads EDW_RAW only.
import dataiku
import pandas as pd
import json

INPUT_DATASET = "edw_all_cells"
OUTPUT_DATASET = "EDW_RAW"
REJECT_DATASET = "EDW_RAW_REJECTS"
CHUNK_SIZE = 50000

# EDW_RAW text columns are TEXT(16777216) in Snowflake (DR_STRUCTURE.csv).
TEXT_MAX_LEN = 16777216
MAX_LEN_BY_COL = {c: TEXT_MAX_LEN for c in (
    "file_rel_path", "parent_folder", "file_name", "extension", "file_sha1", "sheet_name",
    "column_letter", "cell_address", "cell_value", "cell_value_type", "cell_formula",
    "formula_cached_value", "merged_range", "merged_anchor", "cell_comment", "hyperlink",
    "number_format",
)}

DATETIME_COLS = ["file_modified_utc", "extracted_at_utc"]

INPUT_COLUMNS = [
    "file_rel_path","parent_folder","file_name","extension","file_size_bytes",
    "file_modified_utc","file_sha1","sheet_index","sheet_name","sheet_hidden",
    "sheet_max_row","sheet_max_col","row_number","column_number","column_letter",
    "cell_address","cell_value","cell_value_type","cell_formula","formula_cached_value",
    "is_formula","is_merged","merged_range","merged_anchor","cell_comment",
    "hyperlink","number_format","extracted_at_utc"
]

REJECT_EXTRA_COLS = ["reject_reason", "reject_details_json", "chunk_id"]

def normalize_chunk(df):
    df = df.copy()

    missing = [c for c in INPUT_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Missing expected input columns: {missing}")

    df = df[INPUT_COLUMNS]

    raw_datetime = {}
    for col in DATETIME_COLS:
        raw_datetime[col] = df[col].copy()
        df[col] = pd.to_datetime(df[col], errors="coerce")

    for col in ["sheet_hidden", "is_formula", "is_merged"]:
        if col in df.columns:
            df[col] = df[col].astype("boolean")

    return df, raw_datetime

def validate_chunk(df, raw_datetime, chunk_id):
    reject_details = {idx: [] for idx in df.index}
    reject_mask = pd.Series(False, index=df.index)

    for col, max_len in MAX_LEN_BY_COL.items():
        if col not in df.columns:
            continue

        non_null = df[col].notna()
        lengths = pd.Series(0, index=df.index, dtype="int64")
        lengths.loc[non_null] = df.loc[non_null, col].astype(str).str.len()

        too_long = lengths > max_len
        if too_long.any():
            reject_mask = reject_mask | too_long
            for idx in df.index[too_long]:
                reject_details[idx].append({
                    "column": col,
                    "rule": "max_length",
                    "max_len": int(max_len),
                    "actual_len": int(lengths.loc[idx])
                })

    for col in DATETIME_COLS:
        original_non_null = raw_datetime[col].notna()
        invalid_dt = original_non_null & df[col].isna()
        if invalid_dt.any():
            reject_mask = reject_mask | invalid_dt
            for idx in df.index[invalid_dt]:
                reject_details[idx].append({
                    "column": col,
                    "rule": "invalid_datetime"
                })

    valid_df = df.loc[~reject_mask].copy()
    reject_df = df.loc[reject_mask].copy()

    if len(reject_df) > 0:
        reject_df["reject_reason"] = "validation_failed"
        reject_df["reject_details_json"] = [
            json.dumps(reject_details[idx]) for idx in reject_df.index
        ]
        reject_df["chunk_id"] = chunk_id

    return valid_df, reject_df

def coerce_for_output(df):
    df = df.copy()

    for col in MAX_LEN_BY_COL:
        if col in df.columns:
            # astype(object): an all-null text column in the first chunk would otherwise stay
            # float64, and EDW_RAW would be created with that column as FLOAT.
            df[col] = df[col].astype(object).where(df[col].isna(), df[col].astype(str))

    numeric_cols = [
        "file_size_bytes", "sheet_index", "sheet_max_row", "sheet_max_col",
        "row_number", "column_number"
    ]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    return df

print("Starting production-safe chunked load")

inp = dataiku.Dataset(INPUT_DATASET)
good_out = dataiku.Dataset(OUTPUT_DATASET)
reject_out = dataiku.Dataset(REJECT_DATASET)

good_writer = None
reject_writer = None

total_in = 0
total_good = 0
total_reject = 0
chunk_id = 0

try:
    for chunk in inp.iter_dataframes(chunksize=CHUNK_SIZE):
        chunk_id += 1
        total_in += len(chunk)
        print(f"[chunk {chunk_id}] read={len(chunk)} cumulative_input={total_in}")

        chunk, raw_datetime = normalize_chunk(chunk)
        valid_df, reject_df = validate_chunk(chunk, raw_datetime, chunk_id)

        valid_df = coerce_for_output(valid_df)
        reject_df = coerce_for_output(reject_df)

        print(f"[chunk {chunk_id}] valid={len(valid_df)} reject={len(reject_df)}")

        if good_writer is None:
            schema_df = valid_df.head(0) if len(valid_df) > 0 else coerce_for_output(chunk.head(0))
            good_out.write_schema_from_dataframe(schema_df)
            good_writer = good_out.get_writer()
            print(f"[chunk {chunk_id}] initialized {OUTPUT_DATASET}")

        if reject_writer is None:
            reject_schema_df = pd.DataFrame(columns=INPUT_COLUMNS + REJECT_EXTRA_COLS)
            reject_out.write_schema_from_dataframe(reject_schema_df)
            reject_writer = reject_out.get_writer()
            print(f"[chunk {chunk_id}] initialized {REJECT_DATASET}")

        if len(valid_df) > 0:
            good_writer.write_dataframe(valid_df)
            total_good += len(valid_df)

        if len(reject_df) > 0:
            reject_writer.write_dataframe(reject_df)
            total_reject += len(reject_df)

        print(
            f"[chunk {chunk_id}] wrote good={len(valid_df)} reject={len(reject_df)} "
            f"cumulative_good={total_good} cumulative_reject={total_reject}"
        )

    print(f"Finished load input={total_in} good={total_good} reject={total_reject}")

finally:
    if good_writer is not None:
        good_writer.close()
        print(f"Closed writer for {OUTPUT_DATASET}")
    if reject_writer is not None:
        reject_writer.close()
        print(f"Closed writer for {REJECT_DATASET}")
