# 🛒 E-commerce Customer Intelligence Platform

[![MySQL](https://img.shields.io/badge/MySQL-8.0-blue.svg?logo=mysql&logoColor=white)](https://www.mysql.com/)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB.svg?logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.40-FF4B4B.svg?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Plotly](https://img.shields.io/badge/Plotly-Express-3F4F75.svg?logo=plotly&logoColor=white)](https://plotly.com/)

An enterprise-grade **E-commerce Customer Intelligence & Analytics Platform** built with **MySQL 8.0**, **Advanced SQL**, **Python**, and a glassmorphic **Streamlit** dashboard.

The system processes **50,000+ simulated transactions** (scaled in Indian Rupees ₹) across a relational database schema, featuring dynamic RFM segmentation, cohort CLV tracking, churn feature matrix generation, stored procedures, and triggers.

---

## 🌟 Key Features

- **Relational Schema DDL (`schema.sql`)**: 10 normalized tables (`customers`, `products`, `categories`, `orders`, `order_items`, `payments`, `shipping`, `returns`, `reviews`, `coupons`) with composite performance indexes and database views.
- **Automated Database Triggers**:
  - `trg_after_order_item_insert`: Automatically deducts product stock inventory upon purchase.
  - `trg_after_return_approved`: Automatically updates order and payment status to `Refunded` when a return is approved.
- **Transactional Stored Procedures**: `sp_register_customer`, `sp_create_order`, and `sp_add_order_item` for atomic multi-table order placement.
- **Advanced SQL Analytics (`queries.sql`)**:
  - **RFM Customer Segmentation**: Uses `NTILE(5)` window functions to classify customers into *Champions*, *Loyalists*, *At Risk*, or *Lost*.
  - **Cohort Customer Lifetime Value (CLV)**: Tracks monthly cohort revenue evolution over time.
  - **Product Co-Purchase Affinity**: Self-join basket analysis to detect products frequently bought together.
  - **Month-over-Month (MoM) Growth**: Uses `LAG()` window functions to calculate revenue percentage growth.
  - **Churn Feature Matrix**: Flat vector feature extraction for Machine Learning model training.
- **Glassmorphic Streamlit Dashboard (`app.py`)**: Cyberpunk dark theme UI with live interactive Plotly charts, an online SQL execution console, and a live store trigger simulator.

---

## 🏗️ Architecture & Files

| File | Description |
| :--- | :--- |
| **`schema.sql`** | Complete MySQL DDL schema script (tables, views, stored procedures, triggers). |
| **`seed.py`** | PyMySQL transactional batch generator populating 50k+ transactions. |
| **`queries.sql`** | Suite of production-ready analytical SQL queries. |
| **`app.py`** | Streamlit visual web dashboard application. |
| **`requirements.txt`** | Python dependencies manifest. |

---

## 🚀 Quickstart Guide

### 1. Prerequisites
- **MySQL Server 8.0** running on `localhost:3306` (with `root` privileges).
- **Python 3.10+** installed.

### 2. Database Setup
Execute the DDL script to create `ecommerce_intelligence` database:
```bash
mysql -u root -padmin < schema.sql
```

### 3. Populate Database (50k+ Transactions)
Run the transactional PyMySQL seeder script:
```bash
python seed.py
```

### 4. Launch Dashboard
Install requirements and launch the Streamlit app:
```bash
pip install -r requirements.txt
python -m streamlit run app.py
```
Open **`http://localhost:8501`** in your browser.

---

## 📊 Dashboard Preview Tabs
1. **📈 Executive Summary**: Key metrics (AOV, Total Sales, Customers) and MoM Revenue growth scatter plots.
2. **👥 Customer RFM Segments**: Recency, Frequency, Monetary distribution bar charts and Cohort CLV trends.
3. **🎯 Product & Return Analytics**: Co-purchase affinity pairs, Category sales shares, and Refund rates.
4. **💻 SQL Workspace Console**: Live SQL query editor with instant chart generation.
5. **⚙️ Operations & Trigger Simulator**: Interactive stored procedure form & live trigger verification.
