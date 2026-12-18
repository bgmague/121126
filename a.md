EDW TABLES:
AI_STAGING_SAP_METADATA and not sure how to link them: CREATE TABLE "AI_DELIVERY_DEV"."DATAIKU_STAGE"."DATA_READINESS_VW_AI_STAGING_TV_DD04T" ( "ROLLNAME" varchar(30), "DDLANGUAGE" varchar(1), "AS4LOCAL" varchar(1), "AS4VERS" varchar(4), "DDTEXT" varchar(60), "REPTEXT" varchar(55), "SCRTEXT_S" varchar(10), "SCRTEXT_M" varchar(20), "SCRTEXT_L" varchar(40), "ZZOPERATION_TYPE" varchar(1), "ZZUPDATE_ON_UTC" varchar(16777216) ) CREATE TABLE "AI_DELIVERY_DEV"."DATAIKU_STAGE"."DATA_READINESS_VW_AI_STAGING_TV_DD03L" ( "TABNAME" varchar(30), "FIELDNAME" varchar(30), "AS4LOCAL" varchar(1), "AS4VERS" varchar(4), "POSITION" varchar(4), "KEYFLAG" varchar(1), "MANDATORY" varchar(1), "ROLLNAME" varchar(30), "CHECKTABLE" varchar(30), "ADMINFIELD" varchar(1), "INTTYPE" varchar(1), "INTLEN" varchar(6), "REFTABLE" varchar(30), "PRECFIELD" varchar(30), "REFFIELD" varchar(30), "CONROUT" varchar(10), "NOTNULL" varchar(1), "DATATYPE" varchar(4), "LENG" varchar(6), "DECIMALS" varchar(6), "DOMNAME" varchar(30), "SHLPORIGIN" varchar(1), "TABLETYPE" varchar(1), "DEPTH" varchar(2), "COMPTYPE" varchar(1), "REFTYPE" varchar(1), "LANGUFLAG" varchar(1), "DBPOSITION" varchar(4), "ANONYMOUS" varchar(1), "OUTPUTSTYLE" varchar(2), "ZZOPERATION_TYPE" varchar(1), "ZZUPDATE_ON_UTC" varchar(16777216) ) CREATE TABLE "AI_DELIVERY_DEV"."DATAIKU_STAGE"."DATA_READINESS_VW_AI_STAGING_TV_DD02L" ( "TABNAME" varchar(30), "AS4LOCAL" varchar(1), "AS4VERS" varchar(4), "TABCLASS" varchar(8), "SQLTAB" varchar(30), "DATMIN" varchar(10), "DATMAX" varchar(10), "DATAVG" varchar(10), "CLIDEP" varchar(1), "BUFFERED" varchar(1), "COMPRFLAG" varchar(1), "LANGDEP" varchar(1), "ACTFLAG" varchar(1), "APPLCLASS" varchar(4), "AUTHCLASS" varchar(2), "AS4USER" varchar(12), "AS4DATE" varchar(8), "AS4TIME" varchar(6), "MASTERLANG" varchar(1), "MAINFLAG" varchar(1), "CONTFLAG" varchar(1), "RESERVETAB" varchar(4), "GLOBALFLAG" varchar(1), "PROZPUFF" varchar(3), "VIEWCLASS" varchar(1), "VIEWGRANT" varchar(1), "MULTIPLEX" varchar(1), "SHLPEXI" varchar(1), "PROXYTYPE" varchar(1), "EXCLASS" varchar(1), "WRONGCL" varchar(1), "ALWAYSTRP" varchar(1), "ALLDATAINCL" varchar(1), "WITH_PARAMETERS" varchar(1), "EXVIEW_INCLUDED" varchar(1), "KEYMAX_FEATURE" varchar(1), "KEYLEN_FEATURE" varchar(1), "TABLEN_FEATURE" varchar(1), "NONTRP_INCLUDED" varchar(1), "VIEWREF" varchar(30), "VIEWREF_ERR" varchar(1), "ZZOPERATION_TYPE" varchar(1), "ZZUPDATE_CAP_ON_UTC" varchar(16777216), "ZZUPDATE_ON_UTC" varchar(16777216) )

Proposed Scoping:
-- Scope the three SAP Dictionary staging tables before deciding the final joins.
-- Run each query separately and bring back the row counts, duplicate checks,
-- distinct-key counts, and a few sample rows from each section.

-- ============================================================
-- 1) DD03L: field-level structure (likely driving table)
-- ============================================================

-- 1a. Row count
select count(*) as row_count
from AI_DELIVERY_DEV.DATAIKU_STAGE.DATA_READINESS_VW_AI_STAGING_TV_DD03L;

-- 1b. Distinct business/technical key counts
select
    count(distinct TABNAME) as distinct_tabname,
    count(distinct ROLLNAME) as distinct_rollname,
    count(distinct TABNAME || '|' || FIELDNAME) as distinct_tab_field,
    count(distinct TABNAME || '|' || AS4LOCAL || '|' || AS4VERS) as distinct_tab_version,
    count(distinct TABNAME || '|' || FIELDNAME || '|' || AS4LOCAL || '|' || AS4VERS) as distinct_field_version
from AI_DELIVERY_DEV.DATAIKU_STAGE.DATA_READINESS_VW_AI_STAGING_TV_DD03L;

-- 1c. Null profile on likely join columns
select
    sum(case when TABNAME is null then 1 else 0 end) as null_tabname,
    sum(case when FIELDNAME is null then 1 else 0 end) as null_fieldname,
    sum(case when ROLLNAME is null then 1 else 0 end) as null_rollname,
    sum(case when AS4LOCAL is null then 1 else 0 end) as null_as4local,
    sum(case when AS4VERS is null then 1 else 0 end) as null_as4vers
from AI_DELIVERY_DEV.DATAIKU_STAGE.DATA_READINESS_VW_AI_STAGING_TV_DD03L;

-- 1d. Does TABNAME + FIELDNAME already identify one row?
select
    TABNAME,
    FIELDNAME,
    count(*) as row_count
from AI_DELIVERY_DEV.DATAIKU_STAGE.DATA_READINESS_VW_AI_STAGING_TV_DD03L
group by TABNAME, FIELDNAME
having count(*) > 1
order by row_count desc, TABNAME, FIELDNAME
limit 100;

-- 1e. Does TABNAME + FIELDNAME + AS4LOCAL + AS4VERS identify one row?
select
    TABNAME,
    FIELDNAME,
    AS4LOCAL,
    AS4VERS,
    count(*) as row_count
from AI_DELIVERY_DEV.DATAIKU_STAGE.DATA_READINESS_VW_AI_STAGING_TV_DD03L
group by TABNAME, FIELDNAME, AS4LOCAL, AS4VERS
having count(*) > 1
order by row_count desc, TABNAME, FIELDNAME, AS4LOCAL, AS4VERS
limit 100;

-- 1f. Most common technical versions
select
    AS4LOCAL,
    AS4VERS,
    count(*) as row_count
from AI_DELIVERY_DEV.DATAIKU_STAGE.DATA_READINESS_VW_AI_STAGING_TV_DD03L
group by AS4LOCAL, AS4VERS
order by row_count desc;

-- 1g. Sample rows
select *
from AI_DELIVERY_DEV.DATAIKU_STAGE.DATA_READINESS_VW_AI_STAGING_TV_DD03L
limit 50;


-- ============================================================
-- 2) DD02L: table/view header structure
-- ============================================================

-- 2a. Row count
select count(*) as row_count
from AI_DELIVERY_DEV.DATAIKU_STAGE.DATA_READINESS_VW_AI_STAGING_TV_DD02L;

-- 2b. Distinct key counts
select
    count(distinct TABNAME) as distinct_tabname,
    count(distinct TABNAME || '|' || AS4LOCAL || '|' || AS4VERS) as distinct_tab_version,
    count(distinct SQLTAB) as distinct_sqltab,
    count(distinct TABCLASS) as distinct_tabclass,
    count(distinct VIEWCLASS) as distinct_viewclass
from AI_DELIVERY_DEV.DATAIKU_STAGE.DATA_READINESS_VW_AI_STAGING_TV_DD02L;

-- 2c. Null profile on likely join columns
select
    sum(case when TABNAME is null then 1 else 0 end) as null_tabname,
    sum(case when AS4LOCAL is null then 1 else 0 end) as null_as4local,
    sum(case when AS4VERS is null then 1 else 0 end) as null_as4vers,
    sum(case when SQLTAB is null then 1 else 0 end) as null_sqltab
from AI_DELIVERY_DEV.DATAIKU_STAGE.DATA_READINESS_VW_AI_STAGING_TV_DD02L;

-- 2d. Does TABNAME identify one row?
select
    TABNAME,
    count(*) as row_count
from AI_DELIVERY_DEV.DATAIKU_STAGE.DATA_READINESS_VW_AI_STAGING_TV_DD02L
group by TABNAME
having count(*) > 1
order by row_count desc, TABNAME
limit 100;

-- 2e. Does TABNAME + AS4LOCAL + AS4VERS identify one row?
select
    TABNAME,
    AS4LOCAL,
    AS4VERS,
    count(*) as row_count
from AI_DELIVERY_DEV.DATAIKU_STAGE.DATA_READINESS_VW_AI_STAGING_TV_DD02L
group by TABNAME, AS4LOCAL, AS4VERS
having count(*) > 1
order by row_count desc, TABNAME, AS4LOCAL, AS4VERS
limit 100;

-- 2f. Distribution of object types
select
    TABCLASS,
    VIEWCLASS,
    count(*) as row_count
from AI_DELIVERY_DEV.DATAIKU_STAGE.DATA_READINESS_VW_AI_STAGING_TV_DD02L
group by TABCLASS, VIEWCLASS
order by row_count desc, TABCLASS, VIEWCLASS;

-- 2g. Sample rows
select *
from AI_DELIVERY_DEV.DATAIKU_STAGE.DATA_READINESS_VW_AI_STAGING_TV_DD02L
limit 50;


-- ============================================================
-- 3) DD04T: text/label structure by rollname + language
-- ============================================================

-- 3a. Row count
select count(*) as row_count
from AI_DELIVERY_DEV.DATAIKU_STAGE.DATA_READINESS_VW_AI_STAGING_TV_DD04T;

-- 3b. Distinct key counts
select
    count(distinct ROLLNAME) as distinct_rollname,
    count(distinct DDLANGUAGE) as distinct_ddlanguage,
    count(distinct ROLLNAME || '|' || DDLANGUAGE) as distinct_roll_language,
    count(distinct ROLLNAME || '|' || DDLANGUAGE || '|' || AS4LOCAL || '|' || AS4VERS) as distinct_roll_language_version
from AI_DELIVERY_DEV.DATAIKU_STAGE.DATA_READINESS_VW_AI_STAGING_TV_DD04T;

-- 3c. Null profile on likely join/filter columns
select
    sum(case when ROLLNAME is null then 1 else 0 end) as null_rollname,
    sum(case when DDLANGUAGE is null then 1 else 0 end) as null_ddlanguage,
    sum(case when AS4LOCAL is null then 1 else 0 end) as null_as4local,
    sum(case when AS4VERS is null then 1 else 0 end) as null_as4vers,
    sum(case when DDTEXT is null then 1 else 0 end) as null_ddtext
from AI_DELIVERY_DEV.DATAIKU_STAGE.DATA_READINESS_VW_AI_STAGING_TV_DD04T;

-- 3d. Which languages are present?
select
    DDLANGUAGE,
    count(*) as row_count
from AI_DELIVERY_DEV.DATAIKU_STAGE.DATA_READINESS_VW_AI_STAGING_TV_DD04T
group by DDLANGUAGE
order by row_count desc, DDLANGUAGE;

-- 3e. Does ROLLNAME identify one row?
select
    ROLLNAME,
    count(*) as row_count
from AI_DELIVERY_DEV.DATAIKU_STAGE.DATA_READINESS_VW_AI_STAGING_TV_DD04T
group by ROLLNAME
having count(*) > 1
order by row_count desc, ROLLNAME
limit 100;

-- 3f. Does ROLLNAME + DDLANGUAGE identify one row?
select
    ROLLNAME,
    DDLANGUAGE,
    count(*) as row_count
from AI_DELIVERY_DEV.DATAIKU_STAGE.DATA_READINESS_VW_AI_STAGING_TV_DD04T
group by ROLLNAME, DDLANGUAGE
having count(*) > 1
order by row_count desc, ROLLNAME, DDLANGUAGE
limit 100;

-- 3g. Does ROLLNAME + DDLANGUAGE + AS4LOCAL + AS4VERS identify one row?
select
    ROLLNAME,
    DDLANGUAGE,
    AS4LOCAL,
    AS4VERS,
    count(*) as row_count
from AI_DELIVERY_DEV.DATAIKU_STAGE.DATA_READINESS_VW_AI_STAGING_TV_DD04T
group by ROLLNAME, DDLANGUAGE, AS4LOCAL, AS4VERS
having count(*) > 1
order by row_count desc, ROLLNAME, DDLANGUAGE, AS4LOCAL, AS4VERS
limit 100;

-- 3h. Sample rows
select *
from AI_DELIVERY_DEV.DATAIKU_STAGE.DATA_READINESS_VW_AI_STAGING_TV_DD04T
limit 50;


-- ============================================================
-- 4) Cross-table overlap checks before any final join design
-- ============================================================

-- 4a. How many DD03L rows have a DD02L header by TABNAME only?
select
    count(*) as dd03l_rows,
    count(h.TABNAME) as matched_dd02l_rows,
    count(*) - count(h.TABNAME) as unmatched_dd02l_rows
from AI_DELIVERY_DEV.DATAIKU_STAGE.DATA_READINESS_VW_AI_STAGING_TV_DD03L f
left join AI_DELIVERY_DEV.DATAIKU_STAGE.DATA_READINESS_VW_AI_STAGING_TV_DD02L h
    on f.TABNAME = h.TABNAME;

-- 4b. Same check, but with version keys added
select
    count(*) as dd03l_rows,
    count(h.TABNAME) as matched_dd02l_rows,
    count(*) - count(h.TABNAME) as unmatched_dd02l_rows
from AI_DELIVERY_DEV.DATAIKU_STAGE.DATA_READINESS_VW_AI_STAGING_TV_DD03L f
left join AI_DELIVERY_DEV.DATAIKU_STAGE.DATA_READINESS_VW_AI_STAGING_TV_DD02L h
    on  f.TABNAME = h.TABNAME
    and f.AS4LOCAL = h.AS4LOCAL
    and f.AS4VERS = h.AS4VERS;

-- 4c. How many DD03L rows have a DD04T text by ROLLNAME only?
select
    count(*) as dd03l_rows,
    count(t.ROLLNAME) as matched_dd04t_rows,
    count(*) - count(t.ROLLNAME) as unmatched_dd04t_rows
from AI_DELIVERY_DEV.DATAIKU_STAGE.DATA_READINESS_VW_AI_STAGING_TV_DD03L f
left join AI_DELIVERY_DEV.DATAIKU_STAGE.DATA_READINESS_VW_AI_STAGING_TV_DD04T t
    on f.ROLLNAME = t.ROLLNAME;

-- 4d. Same check, but restricted to one language and version keys
-- Replace 'E' if your target language is different.
select
    count(*) as dd03l_rows,
    count(t.ROLLNAME) as matched_dd04t_rows,
    count(*) - count(t.ROLLNAME) as unmatched_dd04t_rows
from AI_DELIVERY_DEV.DATAIKU_STAGE.DATA_READINESS_VW_AI_STAGING_TV_DD03L f
left join AI_DELIVERY_DEV.DATAIKU_STAGE.DATA_READINESS_VW_AI_STAGING_TV_DD04T t
    on  f.ROLLNAME = t.ROLLNAME
    and f.AS4LOCAL = t.AS4LOCAL
    and f.AS4VERS = t.AS4VERS
    and t.DDLANGUAGE = 'E';

-- 4e. Show DD03L rows with no DD02L match on the stricter join
select
    f.TABNAME,
    f.FIELDNAME,
    f.AS4LOCAL,
    f.AS4VERS,
    f.ROLLNAME
from AI_DELIVERY_DEV.DATAIKU_STAGE.DATA_READINESS_VW_AI_STAGING_TV_DD03L f
left join AI_DELIVERY_DEV.DATAIKU_STAGE.DATA_READINESS_VW_AI_STAGING_TV_DD02L h
    on  f.TABNAME = h.TABNAME
    and f.AS4LOCAL = h.AS4LOCAL
    and f.AS4VERS = h.AS4VERS
where h.TABNAME is null
limit 100;

-- 4f. Show DD03L rows with no DD04T match on the stricter join
select
    f.TABNAME,
    f.FIELDNAME,
    f.ROLLNAME,
    f.AS4LOCAL,
    f.AS4VERS
from AI_DELIVERY_DEV.DATAIKU_STAGE.DATA_READINESS_VW_AI_STAGING_TV_DD03L f
left join AI_DELIVERY_DEV.DATAIKU_STAGE.DATA_READINESS_VW_AI_STAGING_TV_DD04T t
    on  f.ROLLNAME = t.ROLLNAME
    and f.AS4LOCAL = t.AS4LOCAL
    and f.AS4VERS = t.AS4VERS
    and t.DDLANGUAGE = 'E'
where t.ROLLNAME is null
limit 100;

-- 4g. Full join preview to see whether row counts inflate
-- Replace 'E' if needed.
select count(*) as joined_row_count
from AI_DELIVERY_DEV.DATAIKU_STAGE.DATA_READINESS_VW_AI_STAGING_TV_DD03L f
left join AI_DELIVERY_DEV.DATAIKU_STAGE.DATA_READINESS_VW_AI_STAGING_TV_DD02L h
    on  f.TABNAME = h.TABNAME
    and f.AS4LOCAL = h.AS4LOCAL
    and f.AS4VERS = h.AS4VERS
left join AI_DELIVERY_DEV.DATAIKU_STAGE.DATA_READINESS_VW_AI_STAGING_TV_DD04T t
    on  f.ROLLNAME = t.ROLLNAME
    and f.AS4LOCAL = t.AS4LOCAL
    and f.AS4VERS = t.AS4VERS
    and t.DDLANGUAGE = 'E';

-- 4h. Check for duplicates after the full join at likely target grain
select
    f.TABNAME,
    f.FIELDNAME,
    count(*) as joined_rows
from AI_DELIVERY_DEV.DATAIKU_STAGE.DATA_READINESS_VW_AI_STAGING_TV_DD03L f
left join AI_DELIVERY_DEV.DATAIKU_STAGE.DATA_READINESS_VW_AI_STAGING_TV_DD02L h
    on  f.TABNAME = h.TABNAME
    and f.AS4LOCAL = h.AS4LOCAL
    and f.AS4VERS = h.AS4VERS
left join AI_DELIVERY_DEV.DATAIKU_STAGE.DATA_READINESS_VW_AI_STAGING_TV_DD04T t
    on  f.ROLLNAME = t.ROLLNAME
    and f.AS4LOCAL = t.AS4LOCAL
    and f.AS4VERS = t.AS4VERS
    and t.DDLANGUAGE = 'E'
group by f.TABNAME, f.FIELDNAME
having count(*) > 1
order by joined_rows desc, f.TABNAME, f.FIELDNAME
limit 100;
