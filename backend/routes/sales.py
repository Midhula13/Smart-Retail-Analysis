from fastapi import APIRouter, HTTPException
from backend.database import execute_query

router = APIRouter()

@router.get("/monthly")
def get_monthly_sales():
    try:
        query = """
            SELECT 
                d.Year,
                d.Month,
                d.Month_Name,
                COUNT(DISTINCT fs.Transaction_ID) as Orders,
                SUM(fs.Quantity) as Total_Quantity,
                SUM(fs.Total_Amount) as Revenue,
                AVG(fs.Total_Amount) as Avg_Order_Value
            FROM Fact_Sales fs
            JOIN Dim_Date d ON fs.Date_Key = d.Date_Key
            GROUP BY d.Year, d.Month, d.Month_Name
            ORDER BY d.Year, d.Month
        """
        return execute_query(query)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/yearly")
def get_yearly_sales():
    try:
        query = """
            SELECT 
                d.Year,
                COUNT(DISTINCT fs.Transaction_ID) as Orders,
                SUM(fs.Quantity) as Total_Quantity,
                SUM(fs.Total_Amount) as Revenue,
                AVG(fs.Total_Amount) as Avg_Order_Value
            FROM Fact_Sales fs
            JOIN Dim_Date d ON fs.Date_Key = d.Date_Key
            GROUP BY d.Year
            ORDER BY d.Year
        """
        return execute_query(query)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/category")
def get_category_sales():
    try:
        query = """
            SELECT 
                dp.Category,
                COUNT(DISTINCT fs.Transaction_ID) as Orders,
                SUM(fs.Quantity) as Total_Quantity,
                SUM(fs.Total_Amount) as Revenue
            FROM Fact_Sales fs
            JOIN Dim_Product dp ON fs.Product_Key = dp.Product_Key
            GROUP BY dp.Category
            ORDER BY Revenue DESC
        """
        return execute_query(query)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/store")
def get_store_sales():
    try:
        query = """
            SELECT 
                ds.Store_Location,
                COUNT(DISTINCT fs.Transaction_ID) as Orders,
                SUM(fs.Quantity) as Total_Quantity,
                SUM(fs.Total_Amount) as Revenue,
                COUNT(DISTINCT fs.Customer_Key) as Unique_Customers
            FROM Fact_Sales fs
            JOIN Dim_Store ds ON fs.Store_Key = ds.Store_Key
            GROUP BY ds.Store_Location
            ORDER BY Revenue DESC
        """
        return execute_query(query)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/top")
def get_top_products(limit: int = 10):
    try:
        query = """
            SELECT 
                dp.Product_Name,
                dp.Category,
                COUNT(DISTINCT fs.Transaction_ID) as Order_Count,
                SUM(fs.Quantity) as Total_Quantity,
                SUM(fs.Total_Amount) as Total_Revenue
            FROM Fact_Sales fs
            JOIN Dim_Product dp ON fs.Product_Key = dp.Product_Key
            GROUP BY dp.Product_Name, dp.Category
            ORDER BY Total_Revenue DESC
            LIMIT %s
        """
        return execute_query(query, (limit,))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
