# 📘 Database Structure Reader for SQL Server

This Python script connects to a **Microsoft SQL Server** database and reads the structure of tables, including **columns** and **foreign key relationships**.
It can either read **specific tables** (provided by name) or **all tables across all schemas**.

You can later use the output JSON to generate a **Mermaid ER diagram** or visualize relationships in your documentation.

---

## ⚙️ Requirements

* Python 3.8+
* SQL Server ODBC driver (v17 or higher)
* Python packages:

  * `pyodbc`
  * `python-dotenv`

Install the dependencies:

```bash
pip install pyodbc python-dotenv
```

---

## 🔐 Step 1. Configure Database Connection

Create a file named `.env` in the same directory as the script:


### 💡 Example configurations

```ini
DB_SERVER=YOUR_SERVER_NAME_OR_IP
DB_DATABASE=YOUR_DATABASE_NAME
DB_TRUSTED_CONNECTION=yes     # "yes" for Windows Auth, "no" for SQL Auth
DB_USER=your_username         # only if DB_TRUSTED_CONNECTION=no
DB_PASSWORD=your_password     # only if DB_TRUSTED_CONNECTION=no
```

---

## 🧠 Step 2. Filter Tables (Optional)

By default, the script reads **all tables** from all schemas.

To limit to specific tables, edit this line in `read_db_structure.py`:

```python
TABLE_NAMES = ["Orders", "Customers", "Products"]
```

---

## 🏃 Step 3. Run the Script

In your terminal:

```bash
python read_db_structure.py
```

The script will connect to your database and print JSON output like:

```json
{
    "dbo.Customers": {
        "columns": [
            {"name": "CustomerID", "type": "int", "max_length": 4, "nullable": false},
            {"name": "Name", "type": "nvarchar", "max_length": 100, "nullable": true}
        ],
        "foreign_keys": []
    },
    "dbo.Orders": {
        "columns": [
            {"name": "OrderID", "type": "int", "max_length": 4, "nullable": false},
            {"name": "CustomerID", "type": "int", "max_length": 4, "nullable": false}
        ],
        "foreign_keys": [
            {
                "constraint": "FK_Orders_Customers",
                "column": "CustomerID",
                "references": "dbo.Customers",
                "ref_column": "CustomerID"
            }
        ]
    }
}
```

---

## ❓ Troubleshooting

| Issue                                               | Possible Cause                 | Solution                                         |
| --------------------------------------------------- | ------------------------------ | ------------------------------------------------ |
| `pyodbc.InterfaceError: Data source name not found` | ODBC Driver not installed      | Install *ODBC Driver 17 for SQL Server*          |
| `Login failed for user`                             | Wrong credentials or auth mode | Check `.env` file and DB permissions             |
| `Timeout expired`                                   | Network or firewall issue      | Verify server connection and port (default 1433) |

---

## 🧰 Notes

* The script only reads **metadata**, never queries actual table data.
* Works for **all schemas** (not just `dbo`).
* Safe for use on production databases (read-only).
