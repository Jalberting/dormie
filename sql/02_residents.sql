-- Dormie demonstration data: resident.
-- Import after 01_schema.sql and any prerequisite seed files listed in README.md.
USE dormie;

INSERT INTO `resident` (`resident_id`, `name`, `username`, `password_hash`, `is_active`, `joined_at`) VALUES (1, 'Alex', 'alex', '$argon2id$v=19$m=65536,t=3,p=4$0F9/vG+f5owcTkJv3gaYdw$qGC1NzX286doWG1E0Wy1MpoDVZ1MoMlrkRjuDyZYGuQ', 1, '2026-10-05 00:00:00.000000');
INSERT INTO `resident` (`resident_id`, `name`, `username`, `password_hash`, `is_active`, `joined_at`) VALUES (2, 'Bea', 'bea', '$argon2id$v=19$m=65536,t=3,p=4$muSp6VSbrAKd2HHi13yzCQ$KxoK32kNB/ejO3gXEDFaaC2RCQoZ4Gro4bhCh8k2E5U', 1, '2026-10-05 00:00:00.000000');
INSERT INTO `resident` (`resident_id`, `name`, `username`, `password_hash`, `is_active`, `joined_at`) VALUES (3, 'Carlo', 'carlo', '$argon2id$v=19$m=65536,t=3,p=4$lxYOY37s9Sb56LSEMrLIFA$1anU2qBVhY/qLM8VabwY4OVjST+tOSuHvo7RJ6UpNIQ', 1, '2026-10-05 00:00:00.000000');
INSERT INTO `resident` (`resident_id`, `name`, `username`, `password_hash`, `is_active`, `joined_at`) VALUES (4, 'Dana', 'dana', '$argon2id$v=19$m=65536,t=3,p=4$pMENMVHTsF2yyPp1zydK7w$M8g62KXFjkYb10U0xlOR2keGxjfNJKYW/f3bnusLFyw', 1, '2026-10-05 00:00:00.000000');
