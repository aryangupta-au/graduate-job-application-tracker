-- Synthetic demonstration rows only (companies are invented and labelled).
INSERT INTO jobs(title, company, location, role_type, description, source, synthetic)
VALUES ('Graduate Software Developer', 'Example Health Systems (synthetic)', 'Melbourne VIC',
        'software-developer', 'Python, React, PostgreSQL, REST API, Docker, Git.',
        'synthetic-sample', 1);
INSERT INTO resume_versions(label, focus) VALUES ('software-v3', 'Software developer');
