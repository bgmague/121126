ModuleNotFoundError                       Traceback (most recent call last)
Cell In[3], line 9
      6 import dataiku
      8 from catalog_lib import constants as C
----> 9 from catalog_lib import data_tools as dt
     10 try:
     11     from catalog_lib import mapping          # new in 3.2.0

File /data/dataiku/dss_data/jupyter-run/dku-workdirs/DATA_READINESS/dr_data_check05dc78a2-dssuser_name.name/project-python-libs/DATA_READINESS/python/catalog_lib/data_tools.py:4
      1 import re
      2 from typing import Optional
----> 4 from langchain_core.tools import tool
      6 from catalog_lib.constants import (
      7     HARD_CAP, MAX_FIELDS, MAX_TERMS, MAX_FIELD_DETAIL_ROWS, MAX_PROFILE_ROWS,
      8     MAX_PROFILE_SOURCES, MAX_CONTEXT_CHARS, MAX_LOGIC_CHARS, TCODE_SOURCE_TABLES,
      9     INTEL_EDW_CATALOG,
     10 )
     12 from catalog_lib.catalog_concepts import CATALOG_CONCEPTS

ModuleNotFoundError: No module named 'langchain_core'

Python: 3.11.13 | code env: base-codeenv
---------------------------------------------------------------------------
NameError                                 Traceback (most recent call last)
Cell In[4], line 21
     13         return "MISSING"
     16 env_rows = [(pkg, ver(pkg), need) for pkg, need in [
     17     ("langchain-core", "library tools (@tool)"), ("pandas", "attachments, this notebook"),
     18     ("openpyxl", ".xlsx attachments"), ("xlrd", ".xls attachments"),
     19     ("python-docx", ".docx attachments"), ("python-pptx", ".pptx attachments"), ("pypdf", ".pdf attachments"),
     20     ("duckdb", "offline mapping tests only")]]
---> 21 show(pd.DataFrame(env_rows, columns=["PACKAGE", "VERSION", "NEEDED_FOR"]), "Packages",
     22      trusted=("PACKAGE", "VERSION", "NEEDED_FOR"))
     23 note("0", "code env", ENV_NAME)
     24 note("0", "Excel attachments readable (openpyxl)", "Y" if ver("openpyxl") != "MISSING" else "N")

NameError: name 'show' is not defined

---------------------------------------------------------------------------
NameError                                 Traceback (most recent call last)
Cell In[5], line 1
----> 1 section("1")
      2 parts = re.findall(r'"((?:[^"]|"")*)"', TBL)
      3 if len(parts) >= 3:

NameError: name 'section' is not defined

---------------------------------------------------------------------------
NameError                                 Traceback (most recent call last)
Cell In[6], line 1
----> 1 section("2")
      2 multi = q("""
      3 SELECT SCOPES, COUNT(*) AS OBJECTS FROM (
      4     SELECT OBJECT_NAME, LISTAGG(DISTINCT ROW_SCOPE, '+') WITHIN GROUP (ORDER BY ROW_SCOPE) AS SCOPES
      5     FROM %s GROUP BY 1) GROUP BY 1 ORDER BY 2 DESC""" % TBL)
      6 show(multi, "ROW_SCOPE combinations per object (more than one = same object in several environments)")

NameError: name 'section' is not defined


1
section("3")
2
areas = q("""
3
SELECT %s AS ENV, SPLIT_PART(UPPER(OBJECT_NAME), '_', 2) AS AREA_TOKEN, COUNT(DISTINCT OBJECT_NAME) AS VW_OBJECTS
4
FROM %s WHERE %s GROUP BY 1, 2 ORDER BY 1, 3 DESC""" % (ENV, TBL, IS_VW))
5
show(areas.groupby("ENV").head(30), "VW_<AREA>_ token, top 30 per ENV")
6
prod_areas = areas[areas["ENV"] == "PROD"]
7
if len(prod_areas):
8
    top5 = round(100.0 * prod_areas["VW_OBJECTS"].head(5).sum() / prod_areas["VW_OBJECTS"].sum(), 1)
9
    note("3", "distinct VW_ area tokens in PROD", len(prod_areas))
10
    note("3", "PROD VW_ objects under the top 5 area tokens %", top5)
11
​
12
if "DOC_SOURCE_SYSTEM" in AVAILABLE:
13
    show(q("""
14
SELECT SPLIT_PART(UPPER(OBJECT_NAME), '_', 2) AS AREA_TOKEN, UPPER(TRIM(DOC_SOURCE_SYSTEM)) AS SOURCE_SYSTEM,
15
       COUNT(DISTINCT OBJECT_NAME) AS VW_OBJECTS
16
FROM %s WHERE %s AND ROW_SCOPE = 'PROD_VIEW' AND NULLIF(TRIM(DOC_SOURCE_SYSTEM), '') IS NOT NULL
17
GROUP BY 1, 2 ORDER BY 3 DESC LIMIT 40""" % (TBL, IS_VW)), "Area token x source system (does the name predict the system?)")
18
​
19
scan = [c for c in ["OBJECT_NAME", "COLUMN_NAME", "DOC_SOURCE_TABLE", "DOC_SOURCE_FIELD", "DOC_ROOT_SOURCES",
20
                    "DOC_LOGIC_TEXT", "AGENT_CONTEXT"] if c in AVAILABLE]
21
pref = values([(p,) for p in CUSTOM_PREFIXES])
22
hits = ", ".join("COUNT_IF(REGEXP_LIKE(UPPER(COALESCE(TO_VARCHAR(c.%s), '')), '(.*[^A-Z0-9])?' || p.P || '.*')) AS %s"
23
                 % (c, c) for c in scan)
24
ydf = q("""
25
WITH p AS (SELECT COLUMN1 AS P FROM VALUES %s)
26
SELECT p.P AS PREFIX, %s FROM p CROSS JOIN %s c GROUP BY 1 ORDER BY 1""" % (pref, hits, TBL))
27
ydf.insert(1, "PREDICTED_AREA", ydf["PREFIX"].map(CUSTOM_PREFIXES))
28
show(ydf, "Rows mentioning each custom prefix, by column", trusted=("PREDICTED_AREA",))
29
note("3", "rows mentioning a custom Y-prefix (any column)", int(ydf[scan].max(axis=1).sum()) if scan else 0)
30
​
31
text = " || ' ' || ".join("COALESCE(TO_VARCHAR(%s), '')" % c for c in scan)
32
ytok = q("""
33
SELECT f.VALUE::STRING AS TOKEN, COUNT(*) AS MENTIONS, COUNT(DISTINCT OBJECT_NAME) AS OBJECTS
34
FROM %s, LATERAL FLATTEN(REGEXP_SUBSTR_ALL(UPPER(%s), '(^|[^A-Z0-9])(Y[A-Z]{2}[A-Z0-9_]*)', 1, 1, 'e', 2)) f
35
GROUP BY 1 ORDER BY 2 DESC LIMIT 200""" % (TBL, text))
36
ytok = ytok[ytok["TOKEN"].str[:3].isin(list(CUSTOM_PREFIXES))].head(40)
37
show(ytok, "Custom Y-prefixed names found (top 40)")
---------------------------------------------------------------------------
NameError                                 Traceback (most recent call last)
Cell In[7], line 1
----> 1 section("3")
      2 areas = q("""
      3 SELECT %s AS ENV, SPLIT_PART(UPPER(OBJECT_NAME), '_', 2) AS AREA_TOKEN, COUNT(DISTINCT OBJECT_NAME) AS VW_OBJECTS
      4 FROM %s WHERE %s GROUP BY 1, 2 ORDER BY 1, 3 DESC""" % (ENV, TBL, IS_VW))
      5 show(areas.groupby("ENV").head(30), "VW_<AREA>_ token, top 30 per ENV")

NameError: name 'section' is not defined

---------------------------------------------------------------------------
NameError                                 Traceback (most recent call last)
Cell In[8], line 1
----> 1 section("4")
      2 tables = sorted(set(SAP_TABLES) | {t for v in TCODES.values() for t in v})
      3 ST, RS = padded("DOC_SOURCE_TABLE"), padded("COALESCE(DOC_ROOT_SOURCES, '') || ' ' || COALESCE(DOC_UPSTREAM_EDW_FIELDS, '')")

NameError: name 'section' is not defined

---------------------------------------------------------------------------
NameError                                 Traceback (most recent call last)
Cell In[9], line 1
----> 1 section("5")
      2 SHAPE = """CASE
      3     WHEN v IS NULL OR v = '' THEN 'BLANK'
      4     WHEN REGEXP_LIKE(v, '[A-Z0-9_/]+[-.][A-Z0-9_/]+') THEN 'QUALIFIED_NAME'
   (...)
      8     WHEN v LIKE '% %' THEN 'WORDS'
      9     ELSE 'OTHER' END"""
     10 for col in ["DOC_SOURCE_FIELD", "DOC_SOURCE_TABLE", "DOC_ROOT_SOURCES", "DOC_UPSTREAM_EDW_FIELDS",
     11             "DOC_TABLE_UPSTREAM_TABLES", "DOC_TABLE_DOWNSTREAM_TABLES", "DOC_SOURCE_SYSTEM", "COLUMN_NAME"]:

NameError: name 'section' is not defined


---------------------------------------------------------------------------
NameError                                 Traceback (most recent call last)
Cell In[10], line 1
----> 1 section("6")
      2 lin_cols = [c for c in ["DOC_TABLE_UPSTREAM_TABLES", "DOC_TABLE_DOWNSTREAM_TABLES", "DOC_ROOT_SOURCES",
      3                         "DOC_UPSTREAM_EDW_FIELDS", "DOC_JOIN_LOGIC", "DOC_FILTER_LOGIC", "DOC_LOGIC_TEXT",
      4                         "DOC_SOURCE_TABLE", "DOC_SOURCE_FIELD"] if c in AVAILABLE]
      5 has = ", ".join("COUNT(DISTINCT CASE WHEN NULLIF(TRIM(TO_VARCHAR(%s)), '') IS NOT NULL THEN OBJECT_NAME END) AS %s"
      6                 % (c, c) for c in lin_cols)

NameError: name 'section' is not defined

---------------------------------------------------------------------------
NameError                                 Traceback (most recent call last)
Cell In[11], line 1
----> 1 section("7")
      2 for col in ["SCR_COVERAGE", "SCR_MASK_DECISION_NORM", "SCR_HAS_SECURITY", "SCR_NAME_TEST_COPY", "DOC_CONFLICT_FLAG"]:
      3     if col in AVAILABLE:

NameError: name 'section' is not defined


---------------------------------------------------------------------------
NameError                                 Traceback (most recent call last)
Cell In[12], line 1
----> 1 section("8")
      2 rows = []
      3 for term in PROBE_SEARCHES:

NameError: name 'section' is not defined


---------------------------------------------------------------------------
NameError                                 Traceback (most recent call last)
Cell In[13], line 1
----> 1 section("9")
      2 try:
      3     from trainer_lib.benchmark import benchmark   # new in 3.2.0

NameError: name 'section' is not defined


1
section("10")
2
LIB_ROW = ("0", "deployed library version (catalog_lib AGENT_VERSION)", str(C.AGENT_VERSION))
3
show(pd.DataFrame([LIB_ROW] + [r for r in SUMMARY if r[1] != LIB_ROW[1]], columns=["SECTION", "METRIC", "VALUE"]),
4
     "Summary", trusted=("SECTION", "METRIC", "VALUE"))
---------------------------------------------------------------------------
NameError                                 Traceback (most recent call last)
Cell In[14], line 1
----> 1 section("10")
      2 LIB_ROW = ("0", "deployed library version (catalog_lib AGENT_VERSION)", str(C.AGENT_VERSION))
      3 show(pd.DataFrame([LIB_ROW] + [r for r in SUMMARY if r[1] != LIB_ROW[1]], columns=["SECTION", "METRIC", "VALUE"]),
      4      "Summary", trusted=("SECTION", "METRIC", "VALUE"))

NameError: name 'section' is not defined
