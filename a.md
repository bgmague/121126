SELECT REGEXP_LIKE('EKKO-EBELN', '(^|.*[^A-Za-z0-9_/])[A-Z0-9_/]+[-.]EBELN([^A-Za-z0-9_].*|$)', 's'),
       REGEXP_LIKE('LIFNR ; KUNNR', '(^|.*[' || CHR(59) || ',]) *KUNNR *([' || CHR(59) || ',].*|$)', 's'),
       REGEXP_LIKE('Receiving Plant (UMWRK)', '.*[(] *UMWRK *[)].*', 's'),
       REGEXP_LIKE('SAP ECC.MDKP ; EKPO', '(^|.*([' || CHR(59) || ',]|[.:/])) *(MDTB|MDKP) *([' || CHR(59) || ',].*|$)', 's'),
       REGEXP_LIKE('SAP:MARC.WERKS', '(^|.*[^A-Z0-9_])(WERKS|MARC)([^A-Z0-9_].*|$)', 's'),
       REGEXP_LIKE('Receiving Plant', '(^|.*[' || CHR(59) || ',]) *(PLANT) *([' || CHR(59) || ',].*|$)', 's');
