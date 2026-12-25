-- ============================================
-- SMART RETAIL ANALYTICS - OLAP QUERIES
-- Star Schema OLAP Operations
-- ============================================

USE smart_retail_dw;

-- ============================================
-- 1. ROLL-UP OPERATIONS
-- ============================================

-- Roll-up: Daily → Monthly → Yearly Sales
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
ORDER BY d.Year, d.Month;

-- Roll-up: Monthly → Yearly Sales
SELECT 
    d.Year,
    COUNT(DISTINCT fs.Transaction_ID) as Total_Orders,
    SUM(fs.Quantity) as Total_Quantity,
    SUM(fs.Total_Amount) as Total_Revenue,
    AVG(fs.Total_Amount) as Avg_Order_Value
FROM Fact_Sales fs
JOIN Dim_Date d ON fs.Date_Key = d.Date_Key
GROUP BY d.Year
ORDER BY d.Year;

-- Roll-up: Category → Overall Sales
SELECT 
    dp.Category,
    COUNT(DISTINCT fs.Transaction_ID) as Total_Orders,
    SUM(fs.Quantity) as Total_Quantity,
    SUM(fs.Total_Amount) as Total_Revenue
FROM Fact_Sales fs
JOIN Dim_Product dp ON fs.Product_Key = dp.Product_Key
GROUP BY dp.Category
ORDER BY Total_Revenue DESC;

-- ============================================
-- 2. DRILL-DOWN OPERATIONS
-- ============================================

-- Drill-down: Year → Month → Day
SELECT 
    d.Year,
    d.Month,
    d.Month_Name,
    d.Day,
    COUNT(DISTINCT fs.Transaction_ID) as Total_Orders,
    SUM(fs.Total_Amount) as Daily_Revenue
FROM Fact_Sales fs
JOIN Dim_Date d ON fs.Date_Key = d.Date_Key
WHERE d.Year = 2024
GROUP BY d.Year, d.Month, d.Day
ORDER BY d.Month, d.Day;

-- Drill-down: Category → Product
SELECT 
    dp.Category,
    dp.Product_Name,
    COUNT(DISTINCT fs.Transaction_ID) as Order_Count,
    SUM(fs.Quantity) as Total_Quantity,
    SUM(fs.Total_Amount) as Total_Revenue
FROM Fact_Sales fs
JOIN Dim_Product dp ON fs.Product_Key = dp.Product_Key
GROUP BY dp.Category, dp.Product_Name
ORDER BY dp.Category, Total_Revenue DESC;

-- Drill-down: Store → Location Details
SELECT 
    ds.Store_Location,
    COUNT(DISTINCT fs.Transaction_ID) as Total_Orders,
    SUM(fs.Total_Amount) as Total_Revenue,
    COUNT(DISTINCT fs.Customer_Key) as Unique_Customers
FROM Fact_Sales fs
JOIN Dim_Store ds ON fs.Store_Key = ds.Store_Key
GROUP BY ds.Store_Location
ORDER BY Total_Revenue DESC;

-- ============================================
-- 3. SLICE OPERATIONS
-- ============================================

-- Slice: Sales for a specific year
SELECT 
    d.Month,
    d.Month_Name,
    COUNT(DISTINCT fs.Transaction_ID) as Orders,
    SUM(fs.Total_Amount) as Revenue
FROM Fact_Sales fs
JOIN Dim_Date d ON fs.Date_Key = d.Date_Key
WHERE d.Year = 2024
GROUP BY d.Month, d.Month_Name
ORDER BY d.Month;

-- Slice: Sales for a specific category
SELECT 
    dp.Category,
    dp.Product_Name,
    SUM(fs.Quantity) as Total_Quantity,
    SUM(fs.Total_Amount) as Total_Revenue
FROM Fact_Sales fs
JOIN Dim_Product dp ON fs.Product_Key = dp.Product_Key
WHERE dp.Category = 'Electronics'
GROUP BY dp.Product_Name
ORDER BY Total_Revenue DESC;

-- Slice: Sales for a specific store location
SELECT 
    ds.Store_Location,
    d.Year,
    d.Month,
    SUM(fs.Total_Amount) as Revenue
FROM Fact_Sales fs
JOIN Dim_Store ds ON fs.Store_Key = ds.Store_Key
JOIN Dim_Date d ON fs.Date_Key = d.Date_Key
WHERE ds.Store_Location = 'New York'
GROUP BY d.Year, d.Month
ORDER BY d.Year, d.Month;

-- ============================================
-- 4. DICE OPERATIONS
-- ============================================

-- Dice: Selected years + selected categories + selected locations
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
WHERE d.Year IN (2023, 2024)
  AND dp.Category IN ('Electronics', 'Clothing', 'Groceries')
  AND ds.Store_Location IN ('New York', 'Los Angeles', 'Chicago')
GROUP BY d.Year, dp.Category, ds.Store_Location
ORDER BY d.Year, dp.Category, ds.Store_Location;

-- Dice: Multiple dimensions combined
SELECT 
    d.Year,
    d.Quarter,
    dp.Category,
    SUM(fs.Total_Amount) as Revenue,
    COUNT(DISTINCT fs.Customer_Key) as Unique_Customers
FROM Fact_Sales fs
JOIN Dim_Date d ON fs.Date_Key = d.Date_Key
JOIN Dim_Product dp ON fs.Product_Key = dp.Product_Key
WHERE d.Year IN (2023, 2024)
  AND d.Quarter IN (1, 2, 3, 4)
  AND dp.Category IN ('Electronics', 'Home & Kitchen', 'Sports')
GROUP BY d.Year, d.Quarter, dp.Category
ORDER BY d.Year, d.Quarter, dp.Category;

-- ============================================
-- 5. PIVOT OPERATIONS
-- ============================================

-- Pivot: Categories across Months (Year 2024)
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
WHERE d.Year = 2024
GROUP BY dp.Category
ORDER BY Total DESC;

-- Pivot: Stores across Years
SELECT 
    ds.Store_Location,
    SUM(CASE WHEN d.Year = 2023 THEN fs.Total_Amount ELSE 0 END) as Year_2023,
    SUM(CASE WHEN d.Year = 2024 THEN fs.Total_Amount ELSE 0 END) as Year_2024,
    SUM(fs.Total_Amount) as Total_Revenue
FROM Fact_Sales fs
JOIN Dim_Store ds ON fs.Store_Key = ds.Store_Key
JOIN Dim_Date d ON fs.Date_Key = d.Date_Key
GROUP BY ds.Store_Location
ORDER BY Total_Revenue DESC;

-- Pivot: Quarterly comparison by Category
SELECT 
    dp.Category,
    SUM(CASE WHEN d.Quarter = 1 THEN fs.Total_Amount ELSE 0 END) as Q1,
    SUM(CASE WHEN d.Quarter = 2 THEN fs.Total_Amount ELSE 0 END) as Q2,
    SUM(CASE WHEN d.Quarter = 3 THEN fs.Total_Amount ELSE 0 END) as Q3,
    SUM(CASE WHEN d.Quarter = 4 THEN fs.Total_Amount ELSE 0 END) as Q4,
    SUM(fs.Total_Amount) as Total
FROM Fact_Sales fs
JOIN Dim_Product dp ON fs.Product_Key = dp.Product_Key
JOIN Dim_Date d ON fs.Date_Key = d.Date_Key
WHERE d.Year = 2024
GROUP BY dp.Category
ORDER BY Total DESC;
