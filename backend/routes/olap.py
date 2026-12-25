from fastapi import APIRouter, HTTPException, Query
from backend.database import execute_query

router = APIRouter()

@router.get("/rollup")
def olap_rollup(level: str = Query("monthly", description="monthly or yearly")):
    try:
        if level == "monthly":
            query = """
                SELECT 
                    d.Year,
                    d.Month,
                    d.Month_Name,
                    COUNT(DISTINCT fs.Transaction_ID) as Total_Orders,
                    SUM(fs.Quantity) as Total_Quantity,
                    SUM(fs.Total_Amount) as Total_Revenue
                FROM Fact_Sales fs
                JOIN Dim_Date d ON fs.Date_Key = d.Date_Key
                GROUP BY d.Year, d.Month, d.Month_Name
                ORDER BY d.Year, d.Month
            """
        elif level == "yearly":
            query = """
                SELECT 
                    d.Year,
                    COUNT(DISTINCT fs.Transaction_ID) as Total_Orders,
                    SUM(fs.Quantity) as Total_Quantity,
                    SUM(fs.Total_Amount) as Total_Revenue
                FROM Fact_Sales fs
                JOIN Dim_Date d ON fs.Date_Key = d.Date_Key
                GROUP BY d.Year
                ORDER BY d.Year
            """
        else:
            raise HTTPException(status_code=400, detail="Invalid level. Use 'monthly' or 'yearly'")
        return execute_query(query)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/drilldown")
def olap_drilldown(year: int = Query(2024, description="Year for drill-down")):
    try:
        query = """
            SELECT 
                d.Year,
                d.Month,
                d.Month_Name,
                d.Day,
                COUNT(DISTINCT fs.Transaction_ID) as Total_Orders,
                SUM(fs.Total_Amount) as Daily_Revenue
            FROM Fact_Sales fs
            JOIN Dim_Date d ON fs.Date_Key = d.Date_Key
            WHERE d.Year = %s
            GROUP BY d.Year, d.Month, d.Day
            ORDER BY d.Month, d.Day
        """
        return execute_query(query, (year,))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/slice")
def olap_slice(
    year: int = Query(None, description="Filter by year"),
    category: str = Query(None, description="Filter by category")
):
    try:
        conditions = []
        params = []
        if year:
            conditions.append("d.Year = %s")
            params.append(year)
        if category:
            conditions.append("dp.Category = %s")
            params.append(category)

        where_clause = "WHERE " + " AND ".join(conditions) if conditions else ""
        query = f"""
            SELECT 
                d.Year,
                d.Month,
                d.Month_Name,
                dp.Category,
                dp.Product_Name,
                COUNT(DISTINCT fs.Transaction_ID) as Orders,
                SUM(fs.Total_Amount) as Revenue
            FROM Fact_Sales fs
            JOIN Dim_Date d ON fs.Date_Key = d.Date_Key
            JOIN Dim_Product dp ON fs.Product_Key = dp.Product_Key
            {where_clause}
            GROUP BY d.Year, d.Month, dp.Category, dp.Product_Name
            ORDER BY d.Year, d.Month, Revenue DESC
        """
        return execute_query(query, tuple(params) if params else None)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/dice")
def olap_dice(
    years: str = Query(None, description="Comma-separated years, e.g., 2023,2024"),
    categories: str = Query(None, description="Comma-separated categories"),
    stores: str = Query(None, description="Comma-separated store locations")
):
    try:
        conditions = []
        params = []
        if years:
            year_list = [int(y.strip()) for y in years.split(",")]
            conditions.append(f"d.Year IN ({','.join(['%s']*len(year_list))})")
            params.extend(year_list)
        if categories:
            cat_list = [c.strip() for c in categories.split(",")]
            conditions.append(f"dp.Category IN ({','.join(['%s']*len(cat_list))})")
            params.extend(cat_list)
        if stores:
            store_list = [s.strip() for s in stores.split(",")]
            conditions.append(f"ds.Store_Location IN ({','.join(['%s']*len(store_list))})")
            params.extend(store_list)

        where_clause = "WHERE " + " AND ".join(conditions) if conditions else ""
        query = f"""
            SELECT 
                d.Year,
                dp.Category,
                ds.Store_Location,
                COUNT(DISTINCT fs.Transaction_ID) as Orders,
                SUM(fs.Total_Amount) as Revenue
            FROM Fact_Sales fs
            JOIN Dim_Date d ON fs.Date_Key = d.Date_Key
            JOIN Dim_Product dp ON fs.Product_Key = dp.Product_Key
            JOIN Dim_Store ds ON fs.Store_Key = ds.Store_Key
            {where_clause}
            GROUP BY d.Year, dp.Category, ds.Store_Location
            ORDER BY d.Year, dp.Category, ds.Store_Location
        """
        return execute_query(query, tuple(params) if params else None)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/pivot")
def olap_pivot(
    rows: str = Query("category", description="Dimension for rows: category, store, year"),
    cols: str = Query("month", description="Dimension for columns: month, quarter, year")
):
    try:
        if rows == "category" and cols == "month":
            query = """
                SELECT 
                    dp.Category,
                    SUM(CASE WHEN d.Month = 1 THEN fs.Total_Amount ELSE 0 END) as Jan,
                    SUM(CASE WHEN d.Month = 2 THEN fs.Total_Amount ELSE 0 END) as Feb,
                    SUM(CASE WHEN d.Month = 3 THEN fs.Total_Amount ELSE 0 END) as Mar,
                    SUM(CASE WHEN d.Month = 4 THEN fs.Total_Amount ELSE 0 END) as Apr,
                    SUM(CASE WHEN d.Month = 5 THEN fs.Total_Amount ELSE 0 END) as May,
                    SUM(CASE WHEN d.Month = 6 THEN fs.Total_Amount ELSE 0 END) as Jun,
                    SUM(CASE WHEN d.Month = 7 THEN fs.Total_Amount ELSE 0 END) as Jul,
                    SUM(CASE WHEN d.Month = 8 THEN fs.Total_Amount ELSE 0 END) as Aug,
                    SUM(CASE WHEN d.Month = 9 THEN fs.Total_Amount ELSE 0 END) as Sep,
                    SUM(CASE WHEN d.Month = 10 THEN fs.Total_Amount ELSE 0 END) as Oct,
                    SUM(CASE WHEN d.Month = 11 THEN fs.Total_Amount ELSE 0 END) as Nov,
                    SUM(CASE WHEN d.Month = 12 THEN fs.Total_Amount ELSE 0 END) as Dec,
                    SUM(fs.Total_Amount) as Total
                FROM Fact_Sales fs
                JOIN Dim_Date d ON fs.Date_Key = d.Date_Key
                JOIN Dim_Product dp ON fs.Product_Key = dp.Product_Key
                GROUP BY dp.Category
                ORDER BY Total DESC
            """
        elif rows == "store" and cols == "year":
            query = """
                SELECT 
                    ds.Store_Location,
                    SUM(CASE WHEN d.Year = 2023 THEN fs.Total_Amount ELSE 0 END) as Year_2023,
                    SUM(CASE WHEN d.Year = 2024 THEN fs.Total_Amount ELSE 0 END) as Year_2024,
                    SUM(fs.Total_Amount) as Total_Revenue
                FROM Fact_Sales fs
                JOIN Dim_Store ds ON fs.Store_Key = ds.Store_Key
                JOIN Dim_Date d ON fs.Date_Key = d.Date_Key
                GROUP BY ds.Store_Location
                ORDER BY Total_Revenue DESC
            """
        else:
            raise HTTPException(status_code=400, detail="Unsupported pivot combination. Use category/month or store/year")
        return execute_query(query)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
