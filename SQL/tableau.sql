SELECT irs.region,
	   loc.state,
	   readmis,
	   pat.tax_bracket as patient_tax_bracket,
	   COUNT(patient_id) AS total_patients, 
	   SUM(pat.income) AS patient_total_income, 
	   SUM(totalcharge) As patient_total_charge,
	   AVG(irs.total_income) AS pop_income,
	   AVG(irs.returns_filed) AS population
FROM patient AS pat
LEFT JOIN location AS loc
	ON pat.location_id = loc.location_id
INNER JOIN irs_data AS irs
	ON loc.state = irs.state
		and pat.tax_bracket = irs.tax_bracket
GROUP BY loc.state, irs.region, readmis, patient_tax_bracket
order by irs.region, state, readmis, patient_tax_bracket