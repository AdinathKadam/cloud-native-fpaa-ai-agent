import psycopg2
from psycopg2.extras import RealDictCursor

from services.config import DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD


def get_db_connection():
    return psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        cursor_factory=RealDictCursor,
        sslmode="require"
    )


def get_financial_context(period: str, entity: str, scenario: str) -> str:
    """
    Real Neon/PostgreSQL access layer using:
    - fact_revenue
    - fact_expense

    Forecast is checked separately and reported if unavailable.
    """

    conn = None
    cur = None

    try:
        conn = get_db_connection()
        cur = conn.cursor()

        # ----------------------------
        # Revenue date range
        # ----------------------------
        cur.execute(
            """
            SELECT
                MIN(date) AS min_date,
                MAX(date) AS max_date
            FROM fact_revenue;
            """
        )
        revenue_date_info = cur.fetchone()

        if not revenue_date_info or not revenue_date_info["max_date"]:
            return """
[REAL DATABASE CONTEXT]
Connected to Neon/PostgreSQL, but fact_revenue contains no rows.
""".strip()

        # ----------------------------
        # Requested month from UI
        # ----------------------------
        cur.execute(
            """
            SELECT TO_DATE(%s, 'Month YYYY')::date AS requested_month_start;
            """,
            (period,)
        )
        requested_row = cur.fetchone()
        requested_month_start = requested_row["requested_month_start"]

        # ----------------------------
        # Check revenue month availability
        # ----------------------------
        cur.execute(
            """
            WITH monthly_data AS (
                SELECT DATE_TRUNC('month', date)::date AS month_start
                FROM fact_revenue
                GROUP BY 1
            )
            SELECT
                EXISTS (
                    SELECT 1
                    FROM monthly_data
                    WHERE month_start = %s
                ) AS requested_exists,
                (
                    SELECT MAX(month_start)
                    FROM monthly_data
                ) AS latest_month_start;
            """,
            (requested_month_start,)
        )
        revenue_period_check = cur.fetchone()

        requested_exists = revenue_period_check["requested_exists"]
        selected_month_start = (
            requested_month_start
            if requested_exists
            else revenue_period_check["latest_month_start"]
        )

        # ----------------------------
        # Revenue current month
        # ----------------------------
        cur.execute(
            """
            SELECT
                DATE_TRUNC('month', date)::date AS month_start,
                SUM(revenue) AS total_revenue,
                COUNT(*) AS row_count,
                COUNT(DISTINCT customer_id) AS distinct_customers
            FROM fact_revenue
            WHERE DATE_TRUNC('month', date)::date = %s
            GROUP BY 1;
            """,
            (selected_month_start,)
        )
        current_revenue_row = cur.fetchone()

        # ----------------------------
        # Revenue prior month
        # ----------------------------
        cur.execute(
            """
            SELECT
                DATE_TRUNC('month', date)::date AS month_start,
                SUM(revenue) AS total_revenue
            FROM fact_revenue
            WHERE DATE_TRUNC('month', date)::date = (%s::date - INTERVAL '1 month')::date
            GROUP BY 1;
            """,
            (selected_month_start,)
        )
        prior_revenue_row = cur.fetchone()

        current_revenue = (
            float(current_revenue_row["total_revenue"])
            if current_revenue_row and current_revenue_row["total_revenue"] is not None
            else 0.0
        )
        prior_revenue = (
            float(prior_revenue_row["total_revenue"])
            if prior_revenue_row and prior_revenue_row["total_revenue"] is not None
            else None
        )

        if prior_revenue is not None and prior_revenue != 0:
            revenue_mom_pct = ((current_revenue - prior_revenue) / prior_revenue) * 100
        else:
            revenue_mom_pct = None

        # ----------------------------
        # Top regions
        # ----------------------------
        cur.execute(
            """
            SELECT
                region,
                SUM(revenue) AS total_revenue
            FROM fact_revenue
            WHERE DATE_TRUNC('month', date)::date = %s
            GROUP BY region
            ORDER BY total_revenue DESC
            LIMIT 5;
            """,
            (selected_month_start,)
        )
        top_regions = cur.fetchall()

        # ----------------------------
        # Top products
        # ----------------------------
        cur.execute(
            """
            SELECT
                product,
                SUM(revenue) AS total_revenue
            FROM fact_revenue
            WHERE DATE_TRUNC('month', date)::date = %s
            GROUP BY product
            ORDER BY total_revenue DESC
            LIMIT 5;
            """,
            (selected_month_start,)
        )
        top_products = cur.fetchall()

        # ----------------------------
        # Expense date range
        # ----------------------------
        cur.execute(
            """
            SELECT
                MIN(date) AS min_date,
                MAX(date) AS max_date
            FROM fact_expense;
            """
        )
        expense_date_info = cur.fetchone()

        # ----------------------------
        # Expense current month
        # ----------------------------
        cur.execute(
            """
            SELECT
                DATE_TRUNC('month', date)::date AS month_start,
                SUM(expense) AS total_expense,
                COUNT(*) AS row_count
            FROM fact_expense
            WHERE DATE_TRUNC('month', date)::date = %s
            GROUP BY 1;
            """,
            (selected_month_start,)
        )
        current_expense_row = cur.fetchone()

        # ----------------------------
        # Expense prior month
        # ----------------------------
        cur.execute(
            """
            SELECT
                DATE_TRUNC('month', date)::date AS month_start,
                SUM(expense) AS total_expense
            FROM fact_expense
            WHERE DATE_TRUNC('month', date)::date = (%s::date - INTERVAL '1 month')::date
            GROUP BY 1;
            """,
            (selected_month_start,)
        )
        prior_expense_row = cur.fetchone()

        current_expense = (
            float(current_expense_row["total_expense"])
            if current_expense_row and current_expense_row["total_expense"] is not None
            else None
        )
        prior_expense = (
            float(prior_expense_row["total_expense"])
            if prior_expense_row and prior_expense_row["total_expense"] is not None
            else None
        )

        if (
            current_expense is not None
            and prior_expense is not None
            and prior_expense != 0
        ):
            expense_mom_pct = ((current_expense - prior_expense) / prior_expense) * 100
        else:
            expense_mom_pct = None

        # ----------------------------
        # Top expense departments
        # ----------------------------
        cur.execute(
            """
            SELECT
                department,
                SUM(expense) AS total_expense
            FROM fact_expense
            WHERE DATE_TRUNC('month', date)::date = %s
            GROUP BY department
            ORDER BY total_expense DESC
            LIMIT 5;
            """,
            (selected_month_start,)
        )
        top_departments = cur.fetchall()

        # ----------------------------
        # Forecast availability
        # ----------------------------
        cur.execute(
            """
            SELECT COUNT(*) AS forecast_rows
            FROM fact_forecast;
            """
        )
        forecast_count_row = cur.fetchone()
        forecast_rows = forecast_count_row["forecast_rows"] if forecast_count_row else 0

        forecast_note = (
            "Forecast data is available in fact_forecast."
            if forecast_rows and forecast_rows > 0
            else "Forecast data is currently unavailable or empty in fact_forecast."
        )

        # ----------------------------
        # Total row counts
        # ----------------------------
        cur.execute("SELECT COUNT(*) AS total_rows FROM fact_revenue;")
        total_revenue_rows = cur.fetchone()["total_rows"]

        cur.execute("SELECT COUNT(*) AS total_rows FROM fact_expense;")
        total_expense_rows = cur.fetchone()["total_rows"]

        # ----------------------------
        # Formatting helpers
        # ----------------------------
        region_lines = [
            f"- {row['region']}: ${float(row['total_revenue']):,.2f}"
            for row in top_regions
        ] if top_regions else ["- None"]

        product_lines = [
            f"- {row['product']}: ${float(row['total_revenue']):,.2f}"
            for row in top_products
        ] if top_products else ["- None"]

        department_lines = [
            f"- {row['department']}: ${float(row['total_expense']):,.2f}"
            for row in top_departments
        ] if top_departments else ["- None"]

        selected_period_label = selected_month_start.strftime("%B %Y")

        fallback_note = (
            f"Requested period '{period}' was not found in fact_revenue, so the latest available month '{selected_period_label}' was used."
            if not requested_exists
            else f"Requested period '{period}' was found and used."
        )

        revenue_mom_line = (
            f"{revenue_mom_pct:.2f}%"
            if revenue_mom_pct is not None
            else "Not available"
        )

        expense_mom_line = (
            f"{expense_mom_pct:.2f}%"
            if expense_mom_pct is not None
            else "Not available"
        )

        expense_total_line = (
            f"${current_expense:,.2f}"
            if current_expense is not None
            else "Not available for selected month"
        )

        return f"""
[REAL DATABASE CONTEXT]

Source Systems:
- Database: {DB_NAME}
- Revenue Table: fact_revenue
- Expense Table: fact_expense
- Forecast Table: fact_forecast

App Parameters:
- Entity: {entity}
- Scenario: {scenario}

Period Handling:
- {fallback_note}
- Revenue Date Range: {revenue_date_info['min_date']} to {revenue_date_info['max_date']}
- Expense Date Range: {expense_date_info['min_date']} to {expense_date_info['max_date'] if expense_date_info else 'N/A'}
- Selected Reporting Month: {selected_period_label}

Revenue Metrics:
- Total Revenue: ${current_revenue:,.2f}
- Revenue MoM %: {revenue_mom_line}
- Distinct Customers: {current_revenue_row['distinct_customers']}
- Revenue Rows in Selected Month: {current_revenue_row['row_count']}
- Total Rows in fact_revenue: {total_revenue_rows}

Expense Metrics:
- Total Expense: {expense_total_line}
- Expense MoM %: {expense_mom_line}
- Expense Rows in Selected Month: {current_expense_row['row_count'] if current_expense_row else 'Not available'}
- Total Rows in fact_expense: {total_expense_rows}

Top Revenue Regions:
{chr(10).join(region_lines)}

Top Revenue Products:
{chr(10).join(product_lines)}

Top Expense Departments:
{chr(10).join(department_lines)}

Forecast Availability:
- {forecast_note}

Instructions for FP&A interpretation:
- Use only the database-backed figures above
- Compare revenue and expense movement where possible
- Do not invent EBITDA, gross margin, or plan-vs-actual if those fields are not directly available
- If forecast-based variance is needed, clearly state whether fact_forecast is available
- Keep the response management-ready and finance-focused
""".strip()

    except Exception as e:
        return f"""
[DATABASE ERROR]
Failed to retrieve financial context.

Error:
{str(e)}
""".strip()

    finally:
        if cur is not None:
            cur.close()
        if conn is not None:
            conn.close()