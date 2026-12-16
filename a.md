EDW SCHEMA:
SRC_SAPECC_ARP
Table Names:
TV_DD03L, DD02L, DD03L, DD04T, DD04L

SAP CUSTOM TCODE SYNTAX:
Table Header	Predicted Alignment
YAF	Aftermarket (Repairs)
YAS	Aftermarket (Repairs)
YQM	Quality
YSC	Supply Chain
YOM	Order Management
YOC	Order Management
YPS	Project Systems/Engineering
YMF	Manufacturing
YCA	Cross Application
YFI	Finance
YRP	Manufacturing
YRC	Supply Chain
YRD	Requirement to Distribution

SQL Once we get access to the tables:

SELECT

    d3.TABNAME    AS "Table Name",

    d2.TABCLASS   AS "Table Class",

    d2.CONTFLAG	  AS "Delivery Class",

    d2.APPLCLASS  AS "Application Class",

    d3.FIELDNAME  AS "Technical Field Name",

    d3.KEYFLAG    AS "Key Field",

    d3.ROLLNAME   AS "Data Element",

    d3.DATATYPE   AS "Data Type",

    d3.LENG       AS "Length",

    d4.DDTEXT     AS "Field Description",

    d4.SCRTEXT_M  AS "Field Name"

FROM YARPLT.DD03L d3

LEFT JOIN YARPLT.DD04T d4

       ON d3.ROLLNAME = d4.ROLLNAME

      AND d4.DDLANGUAGE = 'E'

LEFT JOIN YARPLT.DD02L d2

       ON d3.TABNAME = d2.TABNAME

WHERE d3.ROLLNAME IS NOT NULL

  AND d3.ROLLNAME <> ''

  AND d2.TABCLASS IN ('TRANSP','VIEW')

  AND d3.TABNAME IN (

        'ADRC','ANLA','ANLB','ANLC','AUSP',

        'BNKA','BUT000','BUT020','BUT021_FS',

        'CABN','CAWN','CEPC','CEPCT','CRCA',

        'CRHD','CSKA','CSKB','CSKS','CSKT',

        'EINA','EINE','EKKO','EKPO','EQKT',

        'EQUI','KLAH','KNA1','KNB1','KNB5',

        'KNBK','KNKA','KNKK','KNVV','KSML',

        'KSSK','LFA1','LFB1','LFB5','LFBK',

        'LFC1','LFM1','MAKT','MAPL','MARA',

        'MARC','MARD','MARM','MAST','MBEW',

        'MCHA','MCHB','MDKP','MDTB','MDVM',

        'MLAN','MVKE','PLKO','PLPO','QMEL',

        'SKA1','SKAT','SKB1','STKO','STPO',

        'T001','T001L','T001W','T012','T012K',

        'T399A','YOMT_SBU_CBT'

  )

ORDER BY d3.TABNAME, d3.POSITION;
 
SELECT

    d3.TABNAME    AS "Table Name",

    d2.TABCLASS   AS "Table Class",

    d2.CONTFLAG	  AS "Delivery Class",

    d2.APPLCLASS  AS "Application Class",

    d3.FIELDNAME  AS "Technical Field Name",

    d3.KEYFLAG    AS "Key Field",

    d3.ROLLNAME   AS "Data Element",

    d3.DATATYPE   AS "Data Type",

    d3.LENG       AS "Length",

    d4.DDTEXT     AS "Field Description",

    d4.SCRTEXT_M  AS "Field Name"

FROM DD03L d3

LEFT JOIN DD04T d4

       ON d3.ROLLNAME = d4.ROLLNAME

      AND d4.DDLANGUAGE = 'E'

LEFT JOIN EDW.SRC_SAPECC_AEP.DD02L d2

       ON d3.TABNAME = d2.TABNAME

WHERE d3.ROLLNAME IS NOT NULL

  AND d3.ROLLNAME <> ''

  AND d2.TABCLASS IN ('TRANSP','VIEW')

  AND d3.TABNAME IN (

        'ADRC','ANLA','ANLB','ANLC','AUSP',

        'BNKA','BUT000','BUT020','BUT021_FS',

        'CABN','CAWN','CEPC','CEPCT','CRCA',

        'CRHD','CSKA','CSKB','CSKS','CSKT',

        'EINA','EINE','EKKO','EKPO','EQKT',

        'EQUI','KLAH','KNA1','KNB1','KNB5',

        'KNBK','KNKA','KNKK','KNVV','KSML',

        'KSSK','LFA1','LFB1','LFB5','LFBK',

        'LFC1','LFM1','MAKT','MAPL','MARA',

        'MARC','MARD','MARM','MAST','MBEW',

        'MCHA','MCHB','MDKP','MDTB','MDVM',

        'MLAN','MVKE','PLKO','PLPO','QMEL',

        'SKA1','SKAT','SKB1','STKO','STPO',

        'T001','T001L','T001W','T012','T012K',

        'T399A','YOMT_SBU_CBT'

  )

ORDER BY d3.TABNAME, d3.POSITION;
 
