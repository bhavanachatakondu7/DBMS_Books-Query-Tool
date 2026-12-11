import pandas as pd
import oracledb

CLEANED_FILE = "../data/books_cleaned.csv"   

# DSN for your XE database
dsn = "localhost:1521/XE"
username = "BOOKS_USER"
password = "books_pass"

# Initialize Thick mode
oracledb.init_oracle_client(lib_dir=r"C:\instantclient-basic-windows\instantclient_23_8")

def safe_number(val):
    """Convert to float if possible, else None"""
    try:
        if pd.isna(val):
            return None
        return float(val)
    except Exception:
        return None

def main():
    # Read CSV
    df = pd.read_csv(CLEANED_FILE)
    df = df.where(pd.notnull(df), None)

    connection = oracledb.connect(user=username, password=password, dsn=dsn)
    cursor = connection.cursor()

    sql = """
    INSERT INTO books (
        title, author, rating, voters_count, into_movie,
        gender, hometown, books_num, born_year, works_count,
        publication_year, num_pages, popular_shelves, publisher,
        book_description, rating_5, rating_4, rating_3,
        rating_2, rating_1, rating_total
    ) VALUES (
        :1, :2, :3, :4, :5,
        :6, :7, :8, :9, :10,
        :11, :12, :13, :14,
        :15, :16, :17, :18,
        :19, :20, :21
    )
    """

    data = [
        (
            row["title"],
            row["author"],
            safe_number(row["rating"]),
            safe_number(row["voters_count"]),
            safe_number(row["into_movie"]),
            row["gender"],
            row["hometown"],
            safe_number(row["books-num"]),
            safe_number(row["born_year"]),
            safe_number(row["works-count"]),
            safe_number(row["publication_year"]),
            safe_number(row["num-pages"]),
            row["popular-shelves"],
            row["publisher"],
            row["book-description"],
            safe_number(row["rating_5"]),
            safe_number(row["rating_4"]),
            safe_number(row["rating_3"]),
            safe_number(row["rating_2"]),
            safe_number(row["rating_1"]),
            safe_number(row["rating_total"])
        )
        for _, row in df.iterrows()
    ]

    print("🔎 Sample rows to insert:")
    for r in data[:3]:
        print(r)

    cursor.executemany(sql, data, batcherrors=True)
    connection.commit()

    print(f" Inserted {len(data)} rows into books table")

    cursor.close()
    connection.close()

if __name__ == "__main__":
    main()
