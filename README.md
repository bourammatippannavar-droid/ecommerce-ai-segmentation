# 🚀 Enterprise Customer Intelligence & AI Platform

An end-to-end data analytics and machine learning pipeline that processes raw e-commerce transactional data, applies advanced SQL feature engineering, and groups customer behavior using Unsupervised Machine Learning (K-Means Clustering).

## 🧰 Tech Stack
* **Language:** Python
* **Database & Transformation:** SQL (SQLite3) with Advanced CTEs & Window Functions
* **Machine Learning Engine:** Scikit-Learn (K-Means Clustering & StandardScaler)
* **Interactive Frontend:** Streamlit Framework
* **Data Visualization:** Plotly Express (Interactive 3D Scatter Plots & Cohort Breakdown Donut Charts)

## 📊 Core Features
* **SQL Business-Rule Segmentation:** Implements classic RFM (Recency, Frequency, Monetary) matrix logic to segment customers into actionable lifecycle cohorts.
* **Unsupervised AI Clustering:** Utilizes a K-Means algorithm to mathematically isolate natural behavioral clusters across a 3D vector space.
* **Model Validation Metrics:** Displays a live **Silhouette Score** calculation to validate cluster distance and density.
* **Customer 360 lookup:** Interactive sidebar feature allowing real-time profile search and recommendations by individual Customer ID.
* **Dynamic CSV Data Exporter:** One-click dynamic data extraction allowing automated downloading of specific cohorts for marketing automation suites.

## 🛠️ How To Run Locally
1. Clone the repository to your machine.
2. Install dependencies: `pip install pandas streamlit plotly scikit-learn`
3. Initialize database store: `python setup_db.py`
4. Run the live platform: `streamlit run dashboard.py`