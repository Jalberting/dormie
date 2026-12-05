-- Dormie demonstration data: chore.
-- Import after 01_schema.sql and any prerequisite seed files listed in README.md.
USE dormie;

INSERT INTO `chore` (`chore_id`, `name`, `description`, `frequency`, `due_weekday`, `is_active`) VALUES (1, 'Sweep floor', 'Sweep the common room and hallways. Collect dust and return the broom.', 'weekly', 1, 1);
INSERT INTO `chore` (`chore_id`, `name`, `description`, `frequency`, `due_weekday`, `is_active`) VALUES (2, 'Wash dishes', 'Wash shared dishes, rinse the sink and tidy the drying rack.', 'weekly', 2, 1);
INSERT INTO `chore` (`chore_id`, `name`, `description`, `frequency`, `due_weekday`, `is_active`) VALUES (3, 'Clean bathroom', 'Clean the sink, scrub the toilet and wipe shared surfaces.', 'weekly', 4, 1);
INSERT INTO `chore` (`chore_id`, `name`, `description`, `frequency`, `due_weekday`, `is_active`) VALUES (4, 'Mop floor', 'Mop shared floors and leave the mop clean and dry.', 'weekly', 6, 1);
