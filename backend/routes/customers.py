from fastapi import APIRouter, HTTPException
from backend.database import execute_query

router = APIRouter()

@router.get("/rfm")
def get_rfm():
    try:
        query = """
            SELECT 
                cr.Customer_ID,
                cr.Recency,
                cr.Frequency,
                cr.Monetary,
                cr.R_Score,
                cr.F_Score,
                cr.M_Score,
                cr.RFM_Score
            FROM Customer_RFM cr
            JOIN Dim_Customer dc ON cr.Customer_Key = dc.Customer_Key
            ORDER BY cr.Monetary DESC
        """
        return execute_query(query)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/clusters")
def get_clusters():
    try:
        query = """
            SELECT 
                dc.Customer_ID,
                dc.Customer_Name,
                cc.Cluster_ID,
                cc.Cluster_Name
            FROM Customer_Cluster cc
            JOIN Dim_Customer dc ON cc.Customer_Key = dc.Customer_Key
            ORDER BY cc.Cluster_ID
        """
        return execute_query(query)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/clusters/summary")
def get_cluster_summary():
    try:
        query = """
            SELECT 
                cc.Cluster_Name,
                COUNT(*) as Customer_Count,
                AVG(cr.Recency) as Avg_Recency,
                AVG(cr.Frequency) as Avg_Frequency,
                AVG(cr.Monetary) as Avg_Monetary
            FROM Customer_Cluster cc
            JOIN Customer_RFM cr ON cc.Customer_Key = cr.Customer_Key
            GROUP BY cc.Cluster_Name
            ORDER BY Avg_Monetary DESC
        """
        return execute_query(query)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
