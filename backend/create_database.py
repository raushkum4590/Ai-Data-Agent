import sqlite3
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import string

def create_sample_database():
    """Create a sample business database with complex schema, bad naming, and dirty data"""
    
    conn = sqlite3.connect('sample_business.db')
    cursor = conn.cursor()
    
    # Drop existing tables
    cursor.execute("DROP TABLE IF EXISTS tbl_sales_data_v2")
    cursor.execute("DROP TABLE IF EXISTS customer_info_master")
    cursor.execute("DROP TABLE IF EXISTS prod_catalog_temp")
    cursor.execute("DROP TABLE IF EXISTS emp_records_2023")
    cursor.execute("DROP TABLE IF EXISTS financial_summary_q4")
    
    # Table 1: Sales data with bad naming and dirty data
    cursor.execute('''
    CREATE TABLE tbl_sales_data_v2 (
        id_pk INTEGER PRIMARY KEY,
        cust_id_fk TEXT,
        prod_code_ref TEXT,
        sale_amt_usd REAL,
        qty_sold INTEGER,
        discount_pct REAL,
        sale_date_ts TEXT,
        sales_rep_id TEXT,
        region_code TEXT,
        channel_type TEXT,
        is_returned INTEGER,
        notes_misc TEXT
    )
    ''')
    
    # Table 2: Customer information with unnamed/poorly named columns
    cursor.execute('''
    CREATE TABLE customer_info_master (
        cust_id TEXT PRIMARY KEY,
        col_a TEXT,  -- customer name
        col_b TEXT,  -- email
        col_c TEXT,  -- phone
        field_1 TEXT,  -- address
        field_2 TEXT,  -- city
        field_3 TEXT,  -- state
        zip_postal TEXT,
        customer_segment TEXT,
        registration_date TEXT,
        ltv_calc REAL,  -- lifetime value
        status_flag INTEGER
    )
    ''')
    
    # Table 3: Product catalog with mixed naming conventions
    cursor.execute('''
    CREATE TABLE prod_catalog_temp (
        ProductID TEXT PRIMARY KEY,
        product_name_full TEXT,
        Category_Main TEXT,
        sub_cat TEXT,
        Unit_Price REAL,
        cost_basis REAL,
        supplier_code TEXT,
        IN_STOCK_QTY INTEGER,
        reorder_level INTEGER,
        discontinued_flag TEXT,
        launch_date_orig TEXT
    )
    ''')
    
    # Table 4: Employee records
    cursor.execute('''
    CREATE TABLE emp_records_2023 (
        emp_id_num TEXT PRIMARY KEY,
        first_name TEXT,
        last_name TEXT,
        dept_code TEXT,
        position_title TEXT,
        hire_date_str TEXT,
        salary_annual REAL,
        manager_id TEXT,
        location_office TEXT,
        performance_rating REAL,
        bonus_eligible INTEGER
    )
    ''')
    
    # Table 5: Financial summary with complex structure
    cursor.execute('''
    CREATE TABLE financial_summary_q4 (
        record_id INTEGER PRIMARY KEY,
        metric_name TEXT,
        metric_value REAL,
        period_month INTEGER,
        period_year INTEGER,
        dept_or_region TEXT,
        variance_pct REAL,
        target_value REAL,
        notes_comments TEXT
    )
    ''')
    
    # Generate sample data
    print("Generating sample data...")
    
    # Generate customers
    customers = []
    customer_segments = ['Premium', 'Standard', 'Basic', 'Enterprise', 'SMB']
    states = ['CA', 'NY', 'TX', 'FL', 'IL', 'PA', 'OH', 'GA', 'NC', 'MI']
    
    for i in range(500):
        cust_id = f"CUST_{i+1:04d}"
        name = f"Customer {i+1}"
        email = f"customer{i+1}@email.com" if random.random() > 0.1 else None  # Some missing emails
        phone = f"555-{random.randint(1000,9999)}" if random.random() > 0.15 else ""  # Some missing phones
        address = f"{random.randint(100,9999)} Main St"
        city = f"City{random.randint(1,50)}"
        state = random.choice(states)
        zip_code = f"{random.randint(10000,99999)}"
        segment = random.choice(customer_segments)
        reg_date = (datetime.now() - timedelta(days=random.randint(1, 1095))).strftime('%Y-%m-%d')
        ltv = round(random.uniform(100, 50000), 2)
        status = random.choice([0, 1])
        
        customers.append((cust_id, name, email, phone, address, city, state, zip_code, 
                         segment, reg_date, ltv, status))
    
    cursor.executemany('''
    INSERT INTO customer_info_master 
    (cust_id, col_a, col_b, col_c, field_1, field_2, field_3, zip_postal, 
     customer_segment, registration_date, ltv_calc, status_flag)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', customers)
    
    # Generate products
    products = []
    categories = ['Electronics', 'Clothing', 'Home & Garden', 'Sports', 'Books', 'Automotive']
    subcats = ['Premium', 'Standard', 'Budget', 'Luxury', 'Basic']
    
    for i in range(200):
        prod_id = f"PROD_{i+1:03d}"
        name = f"Product {i+1}"
        category = random.choice(categories)
        subcat = random.choice(subcats)
        price = round(random.uniform(10, 2000), 2)
        cost = round(price * random.uniform(0.3, 0.8), 2)
        supplier = f"SUP_{random.randint(1,20):02d}"
        stock = random.randint(0, 1000)
        reorder = random.randint(10, 100)
        discontinued = random.choice(['Y', 'N', 'PENDING', ''])
        launch_date = (datetime.now() - timedelta(days=random.randint(1, 2000))).strftime('%Y-%m-%d')
        
        products.append((prod_id, name, category, subcat, price, cost, supplier, 
                        stock, reorder, discontinued, launch_date))
    
    cursor.executemany('''
    INSERT INTO prod_catalog_temp 
    (ProductID, product_name_full, Category_Main, sub_cat, Unit_Price, cost_basis,
     supplier_code, IN_STOCK_QTY, reorder_level, discontinued_flag, launch_date_orig)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', products)
    
    # Generate employees
    employees = []
    departments = ['Sales', 'Marketing', 'Engineering', 'Finance', 'HR', 'Operations']
    positions = ['Manager', 'Senior', 'Junior', 'Director', 'Analyst', 'Specialist']
    offices = ['New York', 'San Francisco', 'Chicago', 'Austin', 'Seattle']
    
    for i in range(150):
        emp_id = f"EMP{i+1:04d}"
        first_name = f"First{i+1}"
        last_name = f"Last{i+1}"
        dept = random.choice(departments)
        position = f"{random.choice(positions)} {dept} Specialist"
        hire_date = (datetime.now() - timedelta(days=random.randint(1, 3650))).strftime('%Y-%m-%d')
        salary = round(random.uniform(40000, 200000), 0)
        manager_id = f"EMP{random.randint(1,20):04d}" if i > 20 else None
        office = random.choice(offices)
        performance = round(random.uniform(1.0, 5.0), 1)
        bonus_eligible = random.choice([0, 1])
        
        employees.append((emp_id, first_name, last_name, dept, position, hire_date,
                         salary, manager_id, office, performance, bonus_eligible))
    
    cursor.executemany('''
    INSERT INTO emp_records_2023 
    (emp_id_num, first_name, last_name, dept_code, position_title, hire_date_str,
     salary_annual, manager_id, location_office, performance_rating, bonus_eligible)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', employees)
    
    # Generate sales data
    sales_data = []
    channels = ['Online', 'Retail', 'Phone', 'Partner', 'Direct']
    regions = ['North', 'South', 'East', 'West', 'Central']
    
    # Get customer and product IDs
    cursor.execute("SELECT cust_id FROM customer_info_master")
    customer_ids = [row[0] for row in cursor.fetchall()]
    
    cursor.execute("SELECT ProductID FROM prod_catalog_temp")
    product_ids = [row[0] for row in cursor.fetchall()]
    
    cursor.execute("SELECT emp_id_num FROM emp_records_2023 WHERE dept_code = 'Sales'")
    sales_reps = [row[0] for row in cursor.fetchall()]
    if not sales_reps:
        sales_reps = ['EMP0001', 'EMP0002', 'EMP0003']
    
    for i in range(5000):
        sale_id = i + 1
        cust_id = random.choice(customer_ids)
        prod_id = random.choice(product_ids)
        
        # Get product price for realistic sale amount
        cursor.execute("SELECT Unit_Price FROM prod_catalog_temp WHERE ProductID = ?", (prod_id,))
        price_result = cursor.fetchone()
        base_price = price_result[0] if price_result else 100
        
        qty = random.randint(1, 10)
        discount = random.uniform(0, 0.3) if random.random() > 0.7 else 0
        sale_amt = round(base_price * qty * (1 - discount), 2)
        
        # Add some dirty data
        if random.random() < 0.05:  # 5% chance of dirty data
            sale_amt = sale_amt * random.choice([-1, 0, 999999])  # Negative, zero, or extremely high values
        
        sale_date = (datetime.now() - timedelta(days=random.randint(1, 365))).strftime('%Y-%m-%d %H:%M:%S')
        sales_rep = random.choice(sales_reps)
        region = random.choice(regions)
        channel = random.choice(channels)
        is_returned = 1 if random.random() < 0.1 else 0
        notes = f"Sale note {i}" if random.random() > 0.8 else None
        
        sales_data.append((sale_id, cust_id, prod_id, sale_amt, qty, discount, 
                          sale_date, sales_rep, region, channel, is_returned, notes))
    
    cursor.executemany('''
    INSERT INTO tbl_sales_data_v2 
    (id_pk, cust_id_fk, prod_code_ref, sale_amt_usd, qty_sold, discount_pct,
     sale_date_ts, sales_rep_id, region_code, channel_type, is_returned, notes_misc)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', sales_data)
    
    # Generate financial data
    financial_data = []
    metrics = ['Revenue', 'Costs', 'Profit', 'Marketing Spend', 'R&D Investment', 
               'Customer Acquisition Cost', 'Employee Count', 'Inventory Value']
    departments = ['Sales', 'Marketing', 'Engineering', 'Finance', 'Operations', 'North Region', 
                   'South Region', 'East Region', 'West Region']
    
    record_id = 1
    for month in range(1, 13):
        for metric in metrics:
            for dept in departments[:5]:  # Only use first 5 departments
                base_value = random.uniform(10000, 1000000)
                target = base_value * random.uniform(0.9, 1.2)
                variance = (base_value - target) / target * 100
                
                # Add some seasonal effects
                if metric == 'Revenue' and month in [11, 12]:
                    base_value *= 1.5  # Holiday boost
                
                notes = f"Q{(month-1)//3 + 1} data for {dept}" if random.random() > 0.5 else None
                
                financial_data.append((record_id, metric, round(base_value, 2), month, 2023,
                                     dept, round(variance, 2), round(target, 2), notes))
                record_id += 1
    
    cursor.executemany('''
    INSERT INTO financial_summary_q4 
    (record_id, metric_name, metric_value, period_month, period_year,
     dept_or_region, variance_pct, target_value, notes_comments)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', financial_data)
    
    conn.commit()
    conn.close()
    
    print("Sample database created successfully!")
    print("Database file: sample_business.db")
    print("Tables created:")
    print("- tbl_sales_data_v2 (5000 records)")
    print("- customer_info_master (500 records)")
    print("- prod_catalog_temp (200 records)")
    print("- emp_records_2023 (150 records)")
    print("- financial_summary_q4 (480 records)")

if __name__ == "__main__":
    create_sample_database()