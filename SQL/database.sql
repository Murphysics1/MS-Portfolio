CREATE TABLE public.irs_stg
(
    "STATEFIPS" text, 
	"state" text, 
	zipcode text,
    agi_stub text,
    "N1" text,
    mars1 text,
    "MARS2" text,
    "MARS4" text,
    "PREP" text,
    "N2" text,
    "NUMDEP" text,
    "TOTAL_VITA" text,
    "VITA" text,
	"TCE" text,
	"VITA_EIC" text,
	"RAL" text,
	"RAC" text,
	"ELDERLY" text,
	"A00100" text,
	"N02650" text,
	"A02650" text,
	"N00200" text,
	"A00200" text,
	"N00300" text,
	"A00300" text,
	"N00600" text,
	"A00600" text,
	"N00650" text,
	"A00650" text,
	"N00700" text,
	"A00700" text,
	"N00900" text,
	"A00900" text,
	"N01000" text, 
	"A01000" text,
	"N01400" text,
	"A01400" text,
	"N01700" text,
	"A01700" text,
	"SCHF" text,
	"N02300" text,
	"A02300" text,
	"N02500" text,
	"A02500" text,
	"N26270" text,
	"A26270" text,
	"N02900" text,
	"A02900" text,
	"N03220" text,
	"A03220" text,
	"N03300" text,
	"A03300" text,
	"N03270" text,
	"A03270" text,
	"N03150" text,
	"A03150" text,
	"N03210" text,
	"A03210" text,
	"N03230" text,
	"A03230" text,
	"N03240" text,
	"A03240" text,
	"N04470" text,
	"A04470" text,
	"A00101" text,
	"N18425" text,
	"A18425" text,
	"N18450" text,
	"A18450" text,
	"N18500" text,
	"A18500" text,
	"N18300" text,
	"A18300" text,
	"N19300" text,
	"A19300" text,
	"N19700" text,
	"A19700" text,
	"N04800" text,
	"A04800" text,
	"N05800" text,
	"A05800" text,
	"N09600" text,
	"A09600" text,
	"N05780" text,
	"A05780" text,
	"N07100" text,
	"A07100" text,
	"N07300" text,
	"A07300" text,
	"N07180" text,
	"A07180" text,
	"N07230" text,
	"A07230" text,
	"N07240" text,
	"A07240" text,
	"N07220" text,
	"A07220" text,
	"N07260" text,
	"A07260" text,
	"N09400" text,
	"A09400" text,
	"N85770" text,
	"A85770" text,
	"N85775" text,
	"A85775" text,
	"N09750" text,
	"A09750" text, 
	"N10600" text,
	"A10600" text,
	"N59660" text,
	"A59660" text,
	"N59720" text,
	"A59720" text,
	"N11070" text,
	"A11070" text,
	"N10960" text,
	"A10960" text,
	"N11560" text,
	"A11560" text,
	"N06500" text,
	"A06500" text,
	"N10300" text,
	"A10300" text,
	"N85530" text,
	"A85530" text,
	"N85300" text,
	"A85300" text,
	"N11901" text,
	"A11901" text,
	"N11902" text,
	"A11902" text
);

--TRUNCATE public.irs_stg;

COPY public.irs_stg FROM 'C:\Users\LabUser\Downloads\15zpallagi.csv' WITH (FORMAT CSV, HEADER);

DROP TABLE IF EXISTS public.irs_data;
CREATE TABLE irs_data
(
	"state" char(2),
	tax_bracket text,
	returns_filed integer,
	total_income integer,
	region text
);

INSERT INTO irs_data("state", tax_bracket, returns_filed, total_income, region)
	SELECT DISTINCT "state", 
		   CASE WHEN agi_stub = '1' THEN '<25,000'
		   		WHEN agi_stub = '2' THEN '25,000 - 49,999'
				WHEN agi_stub = '3' THEN '50,000 - 74,999'
				WHEN agi_stub = '4' THEN '75,000 - 99,999'
				WHEN agi_stub = '5' THEN '100,000 - 199,999'
				ELSE '>200,000' END,
		   SUM(CAST("N1" AS NUMERIC)) OVER(PARTITION BY "state", agi_stub),
		   SUM(CAST("A02650" AS NUMERIC)) OVER(PARTITION BY "state", agi_stub),
		   CASE WHEN "state" IN ('AL','FL','VA','OK','MS','AR','WV','KY','DC','SC','GA','NC','MD','TN','TX','LA','DE') THEN 'South'
		   		WHEN "state" IN ('CA','AK','NM','WA','OR','AZ','ID','UT','MT','NV','HI','WY','CO') THEN 'West'
				WHEN "state" IN ('SD','MN','OH','WI','IA','IN','MO','MI','NE','KS','IL','ND') THEN 'Midwest'
				WHEN "state" IN ('PA','MA','NY','VT','NH','NJ','ME','RI','CT') THEN 'Northeast'
				ELSE NULL END AS region
 	FROM irs_stg;

DROP TABLE public.irs_stg;

ALTER TABLE patient
DROP COLUMN IF EXISTS tax_bracket;

ALTER TABLE patient
ADD COLUMN tax_bracket text;

UPDATE patient
SET tax_bracket = CASE WHEN income <25000 THEN '<25,000'
				WHEN income <50000 THEN '25,000 - 49,999'
				WHEN income <75000 THEN '50,000 - 74,999'
				WHEN income <100000 THEN '75,000 - 99,999'
				WHEN income <200000 THEN '100,000 - 199,999'
				ELSE '>200,000' END;