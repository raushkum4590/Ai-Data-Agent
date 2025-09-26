# AI Data Agent - SDE Hiring Assignment

## Overview
This AI Data Agent is designed to answer complex business questions from SQL databases using natural language processing and intelligent query generation. Built specifically for the SDE hiring assignment with focus on handling sophisticated analytical questions.

## Features
- **Conversational Interface**: Chat-based UI for natural language queries
- **Intelligent Query Processing**: Handles vague questions, bad schemas, and unnamed columns
- **Data Visualizations**: Automatic chart generation based on query results
- **Complex Database Support**: Works with dirty data and poorly structured schemas
- **Real-time Analysis**: Instant responses with relevant insights

## Architecture
- **Frontend**: Next.js 15 with React, Tailwind CSS, and Plotly.js for visualizations
- **Backend**: FastAPI with SQLAlchemy, Pandas for data processing
- **Database**: SQLite with sample business data (can be extended to other databases)
- **AI Agent**: Enhanced query processor with pattern matching and schema analysis

## Quick Start

### 1. Install Dependencies

#### Frontend (Next.js)
```bash
npm install
```

#### Backend (Python)
```bash
cd backend
pip install -r requirements.txt
```

### 2. Create Sample Database
```bash
cd backend
python create_database.py
```

### 3. Start the Services

#### Start Backend API (Terminal 1)
```bash
cd backend
python main.py
```

#### Start Frontend (Terminal 2)
```bash
npm run dev
```

### 4. Access the Application
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000

## Sample Questions to Try

### Revenue Analysis
- "What is our total revenue this year?"
- "Show me the top 10 customers by sales amount"
- "Which products generate the most revenue?"

### Customer Insights
- "How many customers do we have in each segment?"
- "What is the average customer lifetime value?"
- "Which regions have the most customers?"

### Product Analysis
- "What are the top selling products?"
- "Which products have the highest profit margins?"
- "Show me products that are out of stock"

### Employee Analytics
- "How many employees are in each department?"
- "What is the average salary by department?"
- "Who are our top performers?"

## Key Challenge Solutions

### Handling Bad Schema
- Intelligent column name mapping
- Pattern recognition for unnamed columns
- Schema analysis and relationship inference

### Processing Vague Questions
- Intent analysis and keyword extraction
- Contextual query generation
- Fallback mechanisms for unclear requests

### Dirty Data Management
- Data cleaning and normalization
- NULL value handling
- Outlier detection and management

## Database Schema

The sample database includes intentionally complex and "dirty" data:

### Tables
1. **tbl_sales_data_v2** - Sales transactions with bad naming
2. **customer_info_master** - Customer data with unnamed columns (col_a, col_b, field_1, etc.)
3. **prod_catalog_temp** - Product catalog with mixed naming conventions
4. **emp_records_2023** - Employee information
5. **financial_summary_q4** - Financial metrics with complex structure
