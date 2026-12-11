import pandas as pd
import re

# File paths
RAW_FILE = "../data/augmented.csv"        # Change path if needed
CLEANED_CSV = "../data/books_cleaned.csv"
CLEANED_XLSX = "../data/books_cleaned.xlsx"


def parse_year(date_str):
    """Extract year from date like '1979/12/17' or '3/29/2012'"""
    try:
        return pd.to_datetime(date_str, errors="coerce").year
    except Exception:
        return None


def parse_rating_dist(rating_str):
    """
    Parse Goodreads rating distribution like:
    '5:19|4:13|3:9|2:7|1:2|total:50'
    into a dictionary.
    """
    if pd.isna(rating_str):
        return {}
    parts = rating_str.split("|")
    dist = {}
    for p in parts:
        if ":" in p:
            key, val = p.split(":")
            key, val = key.strip(), val.strip()
            if val.isdigit():
                dist[key] = int(val)
    return dist


def main():
    print("📂 Loading dataset...")
    df = pd.read_csv(RAW_FILE)
    print("Initial shape:", df.shape)

    # Drop unwanted index column
    if "Unnamed: 0" in df.columns:
        df = df.drop(columns=["Unnamed: 0"])

    # Clean numeric fields
    numeric_cols = ["rating", "voters_count", "books-num", "works-count", "num-pages"]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # Clean year fields
    if "born-at" in df.columns:
        df["born_year"] = df["born-at"].apply(parse_year)
    if "publication-date" in df.columns:
        df["publication_year"] = df["publication-date"].apply(parse_year)

    # Parse rating distribution
    if "rating-dist" in df.columns:
        dist_df = df["rating-dist"].apply(parse_rating_dist).apply(pd.Series)
        df = pd.concat([df, dist_df.add_prefix("rating_")], axis=1)

    # Clean text fields
    text_cols = ["title", "author", "publisher", "book-description", "hometown"]
    for col in text_cols:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()

    # Deduplicate
    df = df.drop_duplicates(subset=["title", "author"])

    # Final cleaned dataset
    cleaned = df[[
        "title", "author", "rating", "voters_count", "into_movie", "gender",
        "hometown", "books-num", "born_year", "works-count", "publication_year",
        "num-pages", "popular-shelves", "publisher", "book-description",
        "rating_5", "rating_4", "rating_3", "rating_2", "rating_1", "rating_total"
    ]].copy()

    print("Final shape:", cleaned.shape)

    # Save files
    cleaned.to_csv(CLEANED_CSV, index=False)
    cleaned.to_excel(CLEANED_XLSX, index=False)

    print(f"✅ Saved cleaned data -> {CLEANED_CSV}, {CLEANED_XLSX}")


if __name__ == "__main__":
    main()
