ALTER TABLE patient
ADD CONSTRAINT fk_patient_survey FOREIGN KEY (patient_id)
REFERENCES survey_responses_addon (patient_id);

ALTER TABLE patient
ADD CONSTRAINT fk_patient_service FOREIGN KEY (patient_id)
REFERENCES servicesaddon (patient_id);