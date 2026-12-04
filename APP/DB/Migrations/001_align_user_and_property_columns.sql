-- MySQL 8.0+. Select the database configured by DB_NAME before applying.
-- Check the columns in each table. Run its ALTER only if it still uses
-- all three original column names and none of the replacement names.
-- For new databases, use the create scripts in APP/DB/Tables.

ALTER TABLE users
    RENAME COLUMN nome TO name,
    RENAME COLUMN telemovel TO phone,
    RENAME COLUMN nif TO tax_id;

ALTER TABLE properties
    RENAME COLUMN nome TO name,
    RENAME COLUMN localidade TO city,
    RENAME COLUMN morada TO address;
