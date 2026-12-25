from fastapi import APIRouter, HTTPException
from backend.database import execute_query

router = APIRouter()

@router.get("/recommendations")
def get_recommendations():
    try:
        query = """
            SELECT 
                cc.Cluster_Name,
                COUNT(*) as Customer_Count,
                ROUND(AVG(cr.Recency), 1) as Avg_Recency,
                ROUND(AVG(cr.Frequency), 1) as Avg_Frequency,
                ROUND(AVG(cr.Monetary), 2) as Avg_Monetary,
                CASE 
                    WHEN AVG(cr.Recency) <= 30 AND AVG(cr.Frequency) >= 10 AND AVG(cr.Monetary) >= 1000
                        THEN 'Provide exclusive loyalty rewards, early access to new products, and premium customer service. Create VIP programs.'
                    WHEN AVG(cr.Recency) <= 60 AND AVG(cr.Frequency) >= 5 AND AVG(cr.Monetary) >= 500
                        THEN 'Offer bundled discounts, loyalty points, and personalized recommendations to increase basket size and frequency.'
                    WHEN AVG(cr.Recency) <= 90 AND AVG(cr.Frequency) >= 2
                        THEN 'Send targeted promotions and reminders. Use email marketing with seasonal offers to increase visit frequency.'
                    WHEN AVG(cr.Recency) > 120 AND AVG(cr.Frequency) <= 2 AND AVG(cr.Monetary) <= 200
                        THEN 'Launch win-back campaigns with special discounts. Send personalized re-engagement emails and surveys.'
                    WHEN AVG(cr.Monetary) >= 800
                        THEN 'Offer premium product lines, exclusive collections, and personalized shopping experiences.'
                    WHEN AVG(cr.Frequency) >= 8
                        THEN 'Introduce subscription models, bulk purchase discounts, and loyalty programs to reward frequent visits.'
                    ELSE 'Analyze segment characteristics further and develop targeted marketing strategies.'
                END as Recommended_Action
            FROM Customer_Cluster cc
            JOIN Customer_RFM cr ON cc.Customer_Key = cr.Customer_Key
            GROUP BY cc.Cluster_Name
            ORDER BY Avg_Monetary DESC
        """
        return execute_query(query)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
