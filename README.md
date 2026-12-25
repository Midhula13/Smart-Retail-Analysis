# Smart Retail Customer Analytics and Decision Support System

A complete Data Warehousing and Data Mining project that collects retail transaction data, performs ETL processing, stores data in CSV-based Data Warehouse using a Star Schema, performs OLAP analysis, applies RFM analysis and K-Means clustering for customer segmentation, and presents results through an interactive Business Intelligence dashboard.

---

## 1. Introduction

This project demonstrates the end-to-end implementation of a retail analytics system combining **Data Warehousing** and **Data Mining** techniques. It transforms raw retail transaction data into actionable business intelligence through a structured pipeline: ETL → Data Warehouse → OLAP → RFM → K-Means Clustering → BI Dashboard → Decision Support.

---

## 2. Problem Statement

Retail businesses generate massive volumes of transactional data daily. Without proper analysis, this data remains underutilized. Businesses struggle to:
- Understand customer behavior patterns
- Identify high-value customer segments
- Make data-driven inventory and marketing decisions
- Track sales performance across dimensions (time, location, product)

---

## 3. Objectives

1. Build a realistic retail transaction dataset
2. Implement a complete ETL pipeline for data preparation
3. Design and populate a Data Warehouse using Star Schema
4. Perform OLAP operations (Roll-up, Drill-down, Slice, Dice, Pivot)
5. Calculate RFM metrics for customer value analysis
6. Apply K-Means clustering for customer segmentation
7. Generate business recommendations for each segment
8. Build an interactive BI dashboard with real API data

---

## 4. Existing Problem

- **Fragmented data**: Sales data stored in separate systems without integration
- **No historical analysis**: Limited ability to track trends over time
- **Manual reporting**: Time-consuming and error-prone
- **Generic marketing**: One-size-fits-all campaigns without customer segmentation
- **No predictive insights**: Reactive rather than proactive decision making

---

## 5. Proposed Solution

A unified analytics platform that:
- Consolidates all retail data into a centralized Data Warehouse
- Enables multidimensional OLAP analysis
- Automatically segments customers using RFM + K-Means
- Provides actionable business recommendations
- Offers real-time dashboard visualization

---

## 6. System Architecture

```
Raw Dataset → ETL Pipeline → CSV Staging → Star Schema Warehouse → OLAP/RFM/K-Means → FastAPI → BI Dashboard
```

**3-Layer Architecture:**
- **Data Layer**: CSV-based Data Warehouse with Fact_Sales and 4 Dimension tables
- **Application Layer**: FastAPI REST API with 15+ endpoints
- **Presentation Layer**: Interactive HTML/Bootstrap/Chart.js dashboard

---

## 7. Technology Stack

| Component | Technology |
|-----------|-----------|
| Language | Python 3.9+ |
| Data Processing | Pandas, NumPy |
| Machine Learning | Scikit-learn |
| Database | CSV Files (Pandas) |
| Backend | FastAPI |
| Frontend | HTML5, Bootstrap 5, Chart.js 4.x |
| Environment | python-dotenv |

---

## 8. Module 1 – Data Collection and ETL Processing

### Data Collection
- Generates 5,000 realistic retail transactions with 15 fields
- Includes Customer_ID, Product_ID, Category, Quantity, Unit_Price, Discount, Transaction_Date, Store_ID, etc.
- No repetitive or obviously random values

### Extract
- Reads raw CSV
- Validates required columns
- Displays record count, data types, missing values, duplicates

### Transform
- Missing value handling
- Duplicate removal
- Data type conversion
- Date standardization (YYYY-MM-DD)
- Invalid value detection and filtering
- Quantity, Price, Discount validation
- **Derived field**: `Total_Amount = Quantity × Unit_Price × (1 - Discount/100)`

### Load
- Saves cleaned data to `data/processed/cleaned_retail.csv`
- Loads into CSV staging file `data/warehouse/staging_sales.csv`

---

## 9. Module 2 – Data Warehouse and OLAP Analysis

### Star Schema

**Fact Table:**
| Field | Type | Description |
|-------|------|-------------|
| Sales_Key | INT | Primary Key |
| Transaction_ID | VARCHAR(50) | Unique transaction ID |
| Customer_Key | INT | FK to Dim_Customer |
| Product_Key | INT | FK to Dim_Product |
| Date_Key | INT | FK to Dim_Date |
| Store_Key | INT | FK to Dim_Store |
| Quantity | INT | Items sold |
| Unit_Price | DECIMAL(10,2) | Price per unit |
| Discount | DECIMAL(5,2) | Discount percentage |
| Total_Amount | DECIMAL(12,2) | Calculated revenue |

**Dimension Tables:**
- **Dim_Customer**: Customer_ID, Customer_Name, Gender, Age
- **Dim_Product**: Product_ID, Product_Name, Category
- **Dim_Date**: Full_Date, Day, Month, Month_Name, Quarter, Year
- **Dim_Store**: Store_ID, Store_Location

### Relationships
- One-to-Many: Each dimension record relates to many fact records
- Referential integrity enforced via foreign keys

---

## 10. Module 3 – Decision Support and Business Intelligence

### RFM Analysis
- **Recency**: Days since last purchase
- **Frequency**: Number of distinct transactions
- **Monetary**: Total amount spent
- Scores: R_Score, F_Score, M_Score (1-5 scale using NTILE)
- Combined RFM_Score

### Data Preprocessing
- Missing value handling
- Outlier detection
- StandardScaler normalization for K-Means

### K-Means Clustering
- Elbow Method for optimal K selection
- Silhouette Score evaluation
- K-Means with scaled RFM features
- Meaningful segment naming based on actual cluster characteristics

### Saved Results
- Cluster assignments stored in `Customer_Cluster` table
- RFM scores stored in `Customer_RFM` table

---

## 11. ETL Process

```
generate_data.py → Creates 5000 realistic transactions
       ↓
extract.py → Validates CSV, reports data quality
       ↓
transform.py → Cleans, deduplicates, derives Total_Amount
       ↓
load.py → Saves to data/warehouse/staging_sales.csv
       ↓
load_warehouse.py → Builds star schema CSV files (dimensions + fact)
```

**One-command execution:**
```bash
python run_all.py
```

---

## 12. Star Schema

The warehouse uses a classic **Star Schema** with:
- 1 central Fact table (`Fact_Sales`)
- 4 surrounding Dimension tables (`Dim_Customer`, `Dim_Product`, `Dim_Date`, `Dim_Store`)

This design optimizes query performance for analytical workloads and enables efficient OLAP operations.

---

## 13. OLAP Operations

| Operation | Description | Example |
|-----------|-------------|---------|
| **Roll-up** | Summarize data to higher level | Daily → Monthly → Yearly sales |
| **Drill-down** | Break down to finer detail | Year → Month → Day |
| **Slice** | Filter on one dimension | Sales for year 2024 |
| **Dice** | Filter on multiple dimensions | 2023-2024, Electronics/Clothing, NY/LA |
| **Pivot** | Cross-tabulation | Categories across months |

All operations implemented in `warehouse/olap_queries.sql` and exposed via FastAPI endpoints.

---

## 14. RFM Analysis

RFM (Recency, Frequency, Monetary) is a proven customer segmentation technique:

- **Recency (R)**: How recently a customer purchased (lower is better)
- **Frequency (F)**: How often they purchase (higher is better)
- **Monetary (M)**: How much they spend (higher is better)

Each metric is scored on a 1-5 scale using NTILE. The combined RFM score identifies customer value tiers.

---

## 15. K-Means Algorithm

K-Means partitions customers into K clusters based on RFM similarity:

1. **Standardize** RFM values using StandardScaler
2. **Find optimal K** using Elbow Method and Silhouette Score
3. **Run K-Means** clustering
4. **Analyze** cluster centroids
5. **Assign names** based on actual characteristics (not hardcoded)

The algorithm ensures clusters are data-driven and meaningful.

---

## 16. Dashboard

A professional, single-page BI dashboard with 6 sections:

1. **KPI Cards**: Total Revenue, Customers, Orders, AOV
2. **Sales Analytics**: Monthly/Yearly revenue, category breakdown, store performance
3. **OLAP Operations**: Interactive filters + dynamic results table
4. **Customer Analytics**: Cluster distribution, RFM charts
5. **K-Means Visualization**: Cluster sizes, characteristics radar chart
6. **Decision Support**: Segment names, metrics, and recommended actions

All data fetched from FastAPI endpoints. No hardcoded values.

---

## 17. Decision Support

Each customer segment receives:
- Segment name
- Customer count
- Average Recency, Frequency, Monetary
- Business interpretation
- Recommended action

Example recommendations:
- **High-Value Loyal**: VIP programs, exclusive rewards
- **At-Risk**: Win-back campaigns, re-engagement emails
- **Regular**: Bundled discounts, loyalty points

---

## 18. Results

The system successfully:
- Generates and processes 5,000+ transactions
- Loads data into a normalized Star Schema
- Performs 5 OLAP operations
- Segments customers into 3-6 meaningful clusters
- Provides data-driven business recommendations
- Serves all analytics via REST API
- Visualizes insights through an interactive dashboard

---

## 19. Advantages

1. **End-to-end automation**: From raw data to dashboard in minutes
2. **Scalable architecture**: Star Schema supports millions of records
3. **Real API integration**: No mock data or hardcoded values
4. **Academic rigor**: Implements standard DWDM concepts (ETL, OLAP, RFM, K-Means)
5. **Actionable insights**: Business recommendations based on actual data
6. **Professional UI**: Clean, responsive dashboard with Chart.js
7. **Maintainable code**: Modular structure, clear separation of concerns

---

## 20. Limitations

1. **Single database**: No distributed data sources
2. **Synthetic data**: Real-world retail data would be more complex
3. **Basic clustering**: K-Means only; could be enhanced with DBSCAN or Hierarchical
4. **Static dashboard**: No real-time streaming or auto-refresh
5. **Limited dimensions**: Could add more dimensions (Customer_Region, Product_Brand, etc.)

---

## 21. Future Enhancements

1. **Real-time data ingestion**: Kafka/Spark streaming
2. **Advanced ML models**: Prophet for forecasting, XGBoost for churn prediction
3. **User authentication**: Role-based access for different stakeholders
4. **Export capabilities**: PDF/Excel reports from dashboard
5. **Mobile app**: React Native or Flutter dashboard
6. **More dimensions**: Time-series forecasting, product recommendations
7. **A/B testing framework**: Test marketing strategies on segments
8. **Integration with POS**: Direct connection to retail systems

---

## 22. Conclusion

This project successfully demonstrates the integration of Data Warehousing and Data Mining techniques to solve real-world retail analytics problems. The system transforms raw transactional data into strategic business insights through a well-structured ETL pipeline, Star Schema data warehouse, multidimensional OLAP analysis, RFM-based customer segmentation, K-Means clustering, and an interactive BI dashboard. The decision support module provides actionable recommendations, making this a complete, production-ready analytics solution suitable for academic demonstration and real-world application.

---

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run everything (ETL + Warehouse + RFM + Clustering)
python run_all.py

# 3. Start backend
python -m backend.main

# 4. Open dashboard
# Open frontend/index.html in browser
```

## Testing

```bash
python test_all.py
```

## Project Structure

```
smart-retail-analytics/
├── backend/           # FastAPI REST API
├── data/              # Raw and processed datasets
├── etl/               # ETL pipeline modules
├── warehouse/         # SQL schemas and OLAP queries
├── analytics/         # RFM, Clustering, Recommendations
├── frontend/          # BI Dashboard
├── run_all.py         # Master runner
├── run_analytics.py   # Analytics-only runner
├── verify_warehouse.py # Warehouse verification
├── test_all.py        # Complete test suite
├── requirements.txt
└── .env
```

---

**Developed for DWDM Academic Project**
