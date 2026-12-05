-- Dormie demonstration data: delegation.
-- Import after 01_schema.sql and any prerequisite seed files listed in README.md.
USE dormie;

INSERT INTO `delegation` (`delegation_id`, `assignment_id`, `substitute_resident_id`, `reason`, `delegated_at`, `status`) VALUES (1, 17, 1, 'I have an unexpected study commitment. Could you help this week?', '2026-11-09 00:30:00.000000', 'accepted');
INSERT INTO `delegation` (`delegation_id`, `assignment_id`, `substitute_resident_id`, `reason`, `delegated_at`, `status`) VALUES (2, 18, 1, 'I have an unexpected study commitment. Could you help this week?', '2026-11-09 00:31:00.000000', 'pending');
