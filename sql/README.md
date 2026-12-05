# Dormie SQL files

The files in this folder set up the database schema and load table-specific demonstration data. Import them into a **fresh** database, in this order:

1. `01_schema.sql` - creates `dormie`, all tables, constraints, indexes, triggers, migration metadata, and the app write-lock row.
2. `02_residents.sql` - resident profiles and password hashes.
3. `03_chores.sql` - chore definitions.
4. `04_weeks.sql` - scheduling weeks.
5. `05_availability.sql` - recurring resident availability.
6. `06_chore_ratings.sql` - resident ratings for chores.
7. `07_assignments.sql` - assignments, completion state, and JSON allocation rationale.
8. `08_delegations.sql` - substitute requests and their statuses.

The assignment file is the largest because each assignment includes its saved explanation as JSON. Text values are written as readable SQL strings. Password hashes and JSON explanations are still long because they contain the actual data; they are not encrypted by the SQL format.

Do not import these seed files into a database that already contains the snapshot; their fixed IDs will conflict with existing rows. The resident data includes password hashes, so keep these files private if they represent real people.