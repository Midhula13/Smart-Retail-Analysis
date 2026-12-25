from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from backend.database import get_kpis as get_dashboard_kpis, get_monthly_sales, get_yearly_sales, get_category_sales, get_store_sales, get_top_products
from backend.database import get_olap_rollup, get_olap_drilldown, get_olap_slice, get_olap_dice, get_olap_pivot
from backend.database import get_rfm, get_clusters, get_cluster_summary, get_recommendations
import os

app = FastAPI(
    title="Smart Retail Analytics API",
    description="REST API for Smart Retail Customer Analytics and Decision Support System",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

frontend_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
if os.path.exists(frontend_path):
    app.mount("/static", StaticFiles(directory=frontend_path), name="static")

@app.get("/", response_class=HTMLResponse)
async def serve_dashboard(request: Request):
    index_path = os.path.join(frontend_path, "index.html")
    if os.path.exists(index_path):
        with open(index_path, "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    return HTMLResponse(content="<h1>Dashboard not found</h1><p>Ensure frontend/index.html exists.</p>", status_code=404)

@app.get("/health")
def health_check():
    warehouse_dir = "data/warehouse"
    required_files = ["Fact_Sales.csv", "Dim_Customer.csv", "Dim_Product.csv", "Dim_Date.csv", "Dim_Store.csv"]
    missing = [f for f in required_files if not os.path.exists(os.path.join(warehouse_dir, f))]
    return {
        "status": "healthy" if not missing else "unhealthy",
        "database": "CSV-based",
        "missing_files": missing
    }

@app.get("/api/dashboard/kpis")
def get_kpis():
    try:
        return get_dashboard_kpis()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

from fastapi import APIRouter

sales_router = APIRouter()
olap_router = APIRouter()
customers_router = APIRouter()
recommendations_router = APIRouter()

@sales_router.get("/monthly")
def api_monthly():
    try:
        return get_monthly_sales()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@sales_router.get("/yearly")
def api_yearly():
    try:
        return get_yearly_sales()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@sales_router.get("/category")
def api_category():
    try:
        return get_category_sales()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@sales_router.get("/store")
def api_store():
    try:
        return get_store_sales()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@sales_router.get("/top")
def api_top(limit: int = 10):
    try:
        return get_top_products(limit)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@olap_router.get("/rollup")
def api_rollup(level: str = "monthly"):
    try:
        return get_olap_rollup(level)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@olap_router.get("/drilldown")
def api_drilldown(year: int = 2024):
    try:
        return get_olap_drilldown(year)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@olap_router.get("/slice")
def api_slice(year: int = None, category: str = None):
    try:
        return get_olap_slice(year, category)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@olap_router.get("/dice")
def api_dice(years: str = None, categories: str = None, stores: str = None):
    try:
        return get_olap_dice(years, categories, stores)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@olap_router.get("/pivot")
def api_pivot(rows: str = "category", cols: str = "month"):
    try:
        return get_olap_pivot(rows, cols)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@customers_router.get("/rfm")
def api_rfm():
    try:
        return get_rfm()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@customers_router.get("/clusters")
def api_clusters():
    try:
        return get_clusters()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@customers_router.get("/clusters/summary")
def api_cluster_summary():
    try:
        return get_cluster_summary()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@recommendations_router.get("/recommendations")
def api_recommendations():
    try:
        return get_recommendations()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

app.include_router(sales_router, prefix="/api/sales", tags=["Sales Analytics"])
app.include_router(olap_router, prefix="/api/olap", tags=["OLAP Operations"])
app.include_router(customers_router, prefix="/api/customers", tags=["Customer Analytics"])
app.include_router(recommendations_router, prefix="/api", tags=["Recommendations"])

if __name__ == "__main__":
    import uvicorn
    print("\n" + "=" * 60)
    print("       SMART RETAIL ANALYTICS - WEB APP")
    print("=" * 60)
    print("\n  Dashboard : http://localhost:8000/")
    print("  API Docs  : http://localhost:8000/docs")
    print("  Health    : http://localhost:8000/health")
    print("\n" + "=" * 60 + "\n")
    uvicorn.run(app, host="0.0.0.0", port=8000)
