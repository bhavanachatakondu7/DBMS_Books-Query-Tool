from flask import Flask, request, jsonify
from flask_cors import CORS
import oracledb

# Initialize Oracle client (update lib_dir path if needed)
oracledb.init_oracle_client(lib_dir=r"C:\instantclient-basic-windows\instantclient_23_8")

app = Flask(__name__)
CORS(app)

# Connection pool
pool = oracledb.create_pool(
    user="BOOKS_USER",         
    password="books_pass",    
    dsn="localhost:1521/XE",    
    min=2,
    max=5,
    increment=1
)

@app.route("/testdb", methods=["GET"])
def test_db():
    """Quick check to see if DB is connected"""
    try:
        with pool.acquire() as conn:
            cur = conn.cursor()
            cur.execute("SELECT 'Connected to Oracle!' FROM dual")
            msg = cur.fetchone()[0]
            return jsonify({"message": msg})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/query", methods=["POST"])
def run_query():
    """Run a SQL query and return results as JSON"""
    data = request.json
    query = data.get("query", "").strip()

    if query.endswith(";"):
        query = query[:-1]

    if not query:
        return jsonify({"status": "error", "message": "No query provided"}), 400

    # ✅ Explicit column list for books table
    books_columns = ["Book_Title", "Author", "Genre", "Book_Review", "Rating"]

    try:
        with pool.acquire() as conn:
            cur = conn.cursor()

            # Replace SELECT * with explicit column names
            if query.lower().startswith("select * from books"):
                query = f"SELECT {', '.join(books_columns)} FROM books"

            cur.execute(query)

            # Column names
            cols = [d[0] for d in cur.description] if cur.description else []

            # Rows
            rows = [row for row in cur]

        # Convert rows to JSON serializable format
        results = []
        for row in rows:
            row_dict = {}
            for i, value in enumerate(row):
                if isinstance(value, oracledb.LOB):
                    row_dict[cols[i]] = value.read()
                else:
                    row_dict[cols[i]] = value
            results.append(row_dict)

        return jsonify({"status": "success", "data": results})

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)

