-- Drop user if exists (optional)
-- DROP USER books_user CASCADE;

-- Create user
CREATE USER books_user IDENTIFIED BY books_pass
    DEFAULT TABLESPACE users
    TEMPORARY TABLESPACE temp
    QUOTA UNLIMITED ON users;

-- Grant permissions
GRANT CONNECT, RESOURCE TO books_user;

-- Switch schema
ALTER SESSION SET CURRENT_SCHEMA = books_user;

-- Drop table if exists
BEGIN
   EXECUTE IMMEDIATE 'DROP TABLE books CASCADE CONSTRAINTS';
EXCEPTION
   WHEN OTHERS THEN NULL;
END;
/

-- Drop sequence if exists
BEGIN
   EXECUTE IMMEDIATE 'DROP SEQUENCE books_seq';
EXCEPTION
   WHEN OTHERS THEN NULL;
END;
/

-- Create sequence
CREATE SEQUENCE books_seq START WITH 1 INCREMENT BY 1;

-- Create books table
CREATE TABLE books (
    id NUMBER PRIMARY KEY,
    title VARCHAR2(500),
    author VARCHAR2(300),
    rating FLOAT,
    voters_count NUMBER,
    into_movie NUMBER(1),
    gender VARCHAR2(20),
    hometown VARCHAR2(300),
    books_num NUMBER,
    born_year NUMBER(4),
    works_count NUMBER,
    publication_year NUMBER(4),
    num_pages NUMBER,
    popular_shelves CLOB,
    publisher VARCHAR2(300),
    book_description CLOB,
    rating_5 NUMBER,
    rating_4 NUMBER,
    rating_3 NUMBER,
    rating_2 NUMBER,
    rating_1 NUMBER,
    rating_total NUMBER
);

-- Trigger to auto-fill id
CREATE OR REPLACE TRIGGER books_bir
BEFORE INSERT ON books
FOR EACH ROW
BEGIN
    IF :new.id IS NULL THEN
        SELECT books_seq.NEXTVAL INTO :new.id FROM dual;
    END IF;
END;
/
