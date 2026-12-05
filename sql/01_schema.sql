-- Dormie MySQL/MariaDB schema: tables, constraints, indexes, triggers, and migration metadata.
-- Import this first, then follow the ordered seed imports in README.md.

-- Generated from the project Alembic migrations.
-- Import once into MySQL 8.0.16+ as an account allowed to create databases.
CREATE DATABASE IF NOT EXISTS dormie CHARACTER SET utf8mb4 COLLATE utf8mb4_bin;
USE dormie;
SET NAMES utf8mb4;

CREATE TABLE alembic_version (
    version_num VARCHAR(32) NOT NULL, 
    CONSTRAINT alembic_version_pkc PRIMARY KEY (version_num)
);

-- Running upgrade  -> d4702198f1a8

CREATE TABLE chore (
    chore_id INTEGER NOT NULL AUTO_INCREMENT, 
    name VARCHAR(100) NOT NULL, 
    description TEXT NOT NULL, 
    frequency VARCHAR(10) NOT NULL, 
    due_weekday INTEGER NOT NULL, 
    is_active BOOL NOT NULL, 
    PRIMARY KEY (chore_id), 
    CHECK (frequency = 'weekly'), 
    CHECK (due_weekday BETWEEN 1 AND 7), 
    CHECK (char_length(trim(name)) BETWEEN 1 AND 100), 
    CHECK (is_active IN (0, 1))
)ENGINE=InnoDB;

CREATE TABLE resident (
    resident_id INTEGER NOT NULL AUTO_INCREMENT, 
    name VARCHAR(100) NOT NULL, 
    username VARCHAR(40) NOT NULL, 
    password_hash VARCHAR(255) NOT NULL, 
    is_active BOOL NOT NULL, 
    joined_at DATETIME NOT NULL, 
    PRIMARY KEY (resident_id), 
    CHECK (char_length(trim(name)) BETWEEN 1 AND 100), 
    UNIQUE (username), 
    CHECK (is_active IN (0, 1))
)ENGINE=InnoDB;

CREATE TABLE week (
    week_id INTEGER NOT NULL AUTO_INCREMENT, 
    start_date DATE NOT NULL, 
    end_date DATE NOT NULL, 
    PRIMARY KEY (week_id), 
    CONSTRAINT week_sunday CHECK (end_date = DATE_ADD(start_date, INTERVAL 6 DAY)), 
    CONSTRAINT week_monday CHECK (WEEKDAY(start_date) = 0), 
    UNIQUE (start_date)
)ENGINE=InnoDB;

CREATE TABLE assignment (
    assignment_id INTEGER NOT NULL AUTO_INCREMENT, 
    resident_id INTEGER NOT NULL, 
    chore_id INTEGER NOT NULL, 
    week_id INTEGER NOT NULL, 
    due_date DATE NOT NULL, 
    workload_points FLOAT NOT NULL, 
    status VARCHAR(12) NOT NULL, 
    completed_at DATETIME, 
    rationale JSON NOT NULL, 
    PRIMARY KEY (assignment_id), 
    CHECK ((status = 'completed' AND completed_at IS NOT NULL) OR (status = 'pending' AND completed_at IS NULL)), 
    CHECK (status IN ('pending','completed')), 
    CHECK (workload_points BETWEEN 1 AND 5), 
    FOREIGN KEY(chore_id) REFERENCES chore (chore_id), 
    FOREIGN KEY(resident_id) REFERENCES resident (resident_id), 
    FOREIGN KEY(week_id) REFERENCES week (week_id), 
    UNIQUE (chore_id, week_id)
)ENGINE=InnoDB;

CREATE INDEX ix_assignment_chore_id ON assignment (chore_id);

CREATE INDEX ix_assignment_resident_id ON assignment (resident_id);

CREATE INDEX ix_assignment_week_id ON assignment (week_id);

CREATE TABLE availability (
    availability_id INTEGER NOT NULL AUTO_INCREMENT, 
    resident_id INTEGER NOT NULL, 
    weekday INTEGER NOT NULL, 
    is_available BOOL NOT NULL, 
    PRIMARY KEY (availability_id), 
    CHECK (weekday BETWEEN 1 AND 7), 
    FOREIGN KEY(resident_id) REFERENCES resident (resident_id), 
    UNIQUE (resident_id, weekday), 
    CHECK (is_available IN (0, 1))
)ENGINE=InnoDB;

CREATE INDEX ix_availability_resident_id ON availability (resident_id);

CREATE TABLE chore_rating (
    rating_id INTEGER NOT NULL AUTO_INCREMENT, 
    resident_id INTEGER NOT NULL, 
    chore_id INTEGER NOT NULL, 
    intensity_rating INTEGER NOT NULL, 
    rated_at DATETIME NOT NULL, 
    PRIMARY KEY (rating_id), 
    CHECK (intensity_rating BETWEEN 1 AND 5), 
    FOREIGN KEY(chore_id) REFERENCES chore (chore_id), 
    FOREIGN KEY(resident_id) REFERENCES resident (resident_id), 
    UNIQUE (resident_id, chore_id)
)ENGINE=InnoDB;

CREATE INDEX ix_chore_rating_chore_id ON chore_rating (chore_id);

CREATE INDEX ix_chore_rating_resident_id ON chore_rating (resident_id);

CREATE TABLE delegation (
    delegation_id INTEGER NOT NULL AUTO_INCREMENT, 
    assignment_id INTEGER NOT NULL, 
    substitute_resident_id INTEGER NOT NULL, 
    reason TEXT NOT NULL, 
    delegated_at DATETIME NOT NULL, 
    status VARCHAR(12) NOT NULL, 
    PRIMARY KEY (delegation_id), 
    CHECK (status IN ('pending','accepted','rejected','cancelled')), 
    CHECK (char_length(trim(reason)) BETWEEN 1 AND 1000), 
    FOREIGN KEY(assignment_id) REFERENCES assignment (assignment_id), 
    FOREIGN KEY(substitute_resident_id) REFERENCES resident (resident_id)
)ENGINE=InnoDB;

CREATE INDEX ix_delegation_assignment_id ON delegation (assignment_id);

CREATE INDEX ix_delegation_substitute_resident_id ON delegation (substitute_resident_id);

INSERT INTO alembic_version (version_num) VALUES ('d4702198f1a8');

-- Running upgrade d4702198f1a8 -> 2a4b_due_date_guards

UPDATE alembic_version SET version_num='2a4b_due_date_guards' WHERE alembic_version.version_num = 'd4702198f1a8';

-- Running upgrade 2a4b_due_date_guards -> 3c5d_integer_validation

UPDATE alembic_version SET version_num='3c5d_integer_validation' WHERE alembic_version.version_num = '2a4b_due_date_guards';

-- Running upgrade 3c5d_integer_validation -> 4d6e_mysql_guards

ALTER TABLE delegation ADD COLUMN live_assignment_id INTEGER GENERATED ALWAYS AS (CASE WHEN status IN ('pending','accepted') THEN assignment_id ELSE NULL END);

CREATE UNIQUE INDEX one_live_delegation ON delegation (live_assignment_id);

CREATE TABLE app_write_lock (
    id INTEGER NOT NULL AUTO_INCREMENT, 
    PRIMARY KEY (id)
)ENGINE=InnoDB;

INSERT INTO app_write_lock (id) VALUES (1);

DELIMITER $$
CREATE TRIGGER assignment_due_insert
          BEFORE INSERT ON assignment FOR EACH ROW
          BEGIN
            IF NOT EXISTS (
              SELECT 1 FROM week w JOIN chore c ON c.chore_id = NEW.chore_id
              WHERE w.week_id = NEW.week_id
                AND NEW.due_date = DATE_ADD(w.start_date, INTERVAL (c.due_weekday - 1) DAY)
            ) THEN
              SIGNAL SQLSTATE '23000' SET MESSAGE_TEXT = 'Assignment due date must match chore and week';
            END IF;
          END$$
DELIMITER ;

DELIMITER $$
CREATE TRIGGER assignment_due_update
          BEFORE UPDATE ON assignment FOR EACH ROW
          BEGIN
            IF NOT EXISTS (
              SELECT 1 FROM week w JOIN chore c ON c.chore_id = NEW.chore_id
              WHERE w.week_id = NEW.week_id
                AND NEW.due_date = DATE_ADD(w.start_date, INTERVAL (c.due_weekday - 1) DAY)
            ) THEN
              SIGNAL SQLSTATE '23000' SET MESSAGE_TEXT = 'Assignment due date must match chore and week';
            END IF;
          END$$
DELIMITER ;

DELIMITER $$
CREATE TRIGGER chore_due_history BEFORE UPDATE ON chore FOR EACH ROW
      BEGIN
        IF NEW.due_weekday != OLD.due_weekday AND EXISTS (
          SELECT 1 FROM assignment WHERE chore_id = OLD.chore_id
        ) THEN
          SIGNAL SQLSTATE '23000' SET MESSAGE_TEXT = 'Retire and replace chores to change historical weekdays';
        END IF;
      END$$
DELIMITER ;

DELIMITER $$
CREATE TRIGGER week_dates_history BEFORE UPDATE ON week FOR EACH ROW
      BEGIN
        IF (NEW.start_date != OLD.start_date OR NEW.end_date != OLD.end_date)
          AND EXISTS (SELECT 1 FROM assignment WHERE week_id = OLD.week_id) THEN
          SIGNAL SQLSTATE '23000' SET MESSAGE_TEXT = 'Assigned week dates are immutable';
        END IF;
      END$$
DELIMITER ;

UPDATE alembic_version SET version_num='4d6e_mysql_guards' WHERE alembic_version.version_num = '3c5d_integer_validation';


