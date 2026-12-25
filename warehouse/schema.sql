-- ============================================
-- SMART RETAIL ANALYTICS - DATA WAREHOUSE SCHEMA
-- Star Schema for Retail Analytics
-- ============================================

-- Create database if not exists
CREATE DATABASE IF NOT EXISTS smart_retail_dw;
USE smart_retail_dw;

-- ============================================
-- DIMENSION: Dim_Customer
-- ============================================
CREATE TABLE IF NOT EXISTS Dim_Customer (
    Customer_Key INT PRIMARY KEY AUTO_INCREMENT,
    Customer_ID VARCHAR(50) NOT NULL UNIQUE,
    Customer_Name VARCHAR(100) NOT NULL,
    Gender VARCHAR(10),
    Age INT,
    INDEX idx_customer_id (Customer_ID)
);

-- ============================================
-- DIMENSION: Dim_Product
-- ============================================
CREATE TABLE IF NOT EXISTS Dim_Product (
    Product_Key INT PRIMARY KEY AUTO_INCREMENT,
    Product_ID VARCHAR(50) NOT NULL UNIQUE,
    Product_Name VARCHAR(100) NOT NULL,
    Category VARCHAR(50) NOT NULL,
    INDEX idx_product_id (Product_ID),
    INDEX idx_category (Category)
);

-- ============================================
-- DIMENSION: Dim_Date
-- ============================================
CREATE TABLE IF NOT EXISTS Dim_Date (
    Date_Key INT PRIMARY KEY AUTO_INCREMENT,
    Full_Date DATE NOT NULL UNIQUE,
    Day INT NOT NULL,
    Month INT NOT NULL,
    Month_Name VARCHAR(20) NOT NULL,
    Quarter INT NOT NULL,
    Year INT NOT NULL,
    INDEX idx_full_date (Full_Date),
    INDEX idx_year_month (Year, Month)
);

-- ============================================
-- DIMENSION: Dim_Store
-- ============================================
CREATE TABLE IF NOT EXISTS Dim_Store (
    Store_Key INT PRIMARY KEY AUTO_INCREMENT,
    Store_ID VARCHAR(50) NOT NULL UNIQUE,
    Store_Location VARCHAR(100) NOT NULL,
    INDEX idx_store_id (Store_ID)
);

-- ============================================
-- FACT: Fact_Sales
-- ============================================
CREATE TABLE IF NOT EXISTS Fact_Sales (
    Sales_Key INT PRIMARY KEY AUTO_INCREMENT,
    Transaction_ID VARCHAR(50) NOT NULL,
    Customer_Key INT NOT NULL,
    Product_Key INT NOT NULL,
    Date_Key INT NOT NULL,
    Store_Key INT NOT NULL,
    Quantity INT NOT NULL,
    Unit_Price DECIMAL(10, 2) NOT NULL,
    Discount DECIMAL(5, 2) DEFAULT 0.00,
    Total_Amount DECIMAL(12, 2) NOT NULL,
    FOREIGN KEY (Customer_Key) REFERENCES Dim_Customer(Customer_Key),
    FOREIGN KEY (Product_Key) REFERENCES Dim_Product(Product_Key),
    FOREIGN KEY (Date_Key) REFERENCES Dim_Date(Date_Key),
    FOREIGN KEY (Store_Key) REFERENCES Dim_Store(Store_Key),
    INDEX idx_transaction_id (Transaction_ID),
    INDEX idx_customer_key (Customer_Key),
    INDEX idx_product_key (Product_Key),
    INDEX idx_date_key (Date_Key),
    INDEX idx_store_key (Store_Key),
    INDEX idx_total_amount (Total_Amount)
);

-- ============================================
-- ANALYTICS: Customer_RFM
-- ============================================
CREATE TABLE IF NOT EXISTS Customer_RFM (
    Customer_Key INT PRIMARY KEY,
    Customer_ID VARCHAR(50) NOT NULL,
    Recency INT NOT NULL,
    Frequency INT NOT NULL,
    Monetary DECIMAL(12, 2) NOT NULL,
    R_Score INT,
    F_Score INT,
    M_Score INT,
    RFM_Score VARCHAR(10),
    FOREIGN KEY (Customer_Key) REFERENCES Dim_Customer(Customer_Key)
);

-- ============================================
-- ANALYTICS: Customer_Cluster
-- ============================================
CREATE TABLE IF NOT EXISTS Customer_Cluster (
    Customer_Key INT PRIMARY KEY,
    Customer_ID VARCHAR(50) NOT NULL,
    Cluster_ID INT NOT NULL,
    Cluster_Name VARCHAR(50) NOT NULL,
    FOREIGN KEY (Customer_Key) REFERENCES Dim_Customer(Customer_Key)
);

-- ============================================
-- STAGING: Staging_Sales (for ETL)
-- ============================================
CREATE TABLE IF NOT EXISTS Staging_Sales (
    Transaction_ID VARCHAR(50),
    Customer_ID VARCHAR(50),
    Customer_Name VARCHAR(100),
    Gender VARCHAR(10),
    Age INT,
    Product_ID VARCHAR(50),
    Product_Name VARCHAR(100),
    Category VARCHAR(50),
    Quantity INT,
    Unit_Price DECIMAL(10,2),
    Discount DECIMAL(5,2),
    Transaction_Date DATE,
    Store_ID VARCHAR(50),
    Store_Location VARCHAR(100),
    Payment_Method VARCHAR(50),
    Total_Amount DECIMAL(12,2)
);
