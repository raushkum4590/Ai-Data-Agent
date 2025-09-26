import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import sqlite3
import pandas as pd
import json
import openai
from typing import List, Dict, Any, Optional
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
import re
import logging
from sqlalchemy import create_engine, inspect, text
from contextlib import contextmanager
from enhanced_agent import EnhancedQueryProcessor

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="AI Data Agent", description="Conversational SQL Database Assistant")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class QueryRequest(BaseModel):
    question: str
    database_path: Optional[str] = None

class QueryResponse(BaseModel):
    answer: str
    sql_query: str
    data: List[Dict[str, Any]]
    charts: List[Dict[str, Any]]
    metadata: Dict[str, Any]

class AIDataAgent:
    def __init__(self, database_path: str = "sample_business.db"):
        self.database_path = database_path
        self.engine = create_engine(f"sqlite:///{database_path}")
        self.enhanced_processor = EnhancedQueryProcessor()
        
        # Set up OpenAI (you'll need to add your API key)
        # openai.api_key = os.getenv("OPENAI_API_KEY")
        
    @contextmanager
    def get_db_connection(self):
        conn = sqlite3.connect(self.database_path)
        try:
            yield conn
        finally:
            conn.close()
    
    def analyze_database_schema(self) -> Dict[str, Any]:
        """Analyze the database schema to understand structure"""
        inspector = inspect(self.engine)
        schema_info = {}
        
        for table_name in inspector.get_table_names():
            columns = inspector.get_columns(table_name)
            schema_info[table_name] = {
                "columns": [{"name": col["name"], "type": str(col["type"])} for col in columns],
                "sample_data": self.get_sample_data(table_name, 3)
            }
        
        return schema_info
    
    def get_sample_data(self, table_name: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Get sample data from a table"""
        try:
            with self.get_db_connection() as conn:
                df = pd.read_sql_query(f"SELECT * FROM {table_name} LIMIT {limit}", conn)
                return df.to_dict('records')
        except Exception as e:
            logger.error(f"Error getting sample data from {table_name}: {e}")
            return []
    
    def clean_column_names(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean and standardize column names"""
        df.columns = [self.standardize_column_name(col) for col in df.columns]
        return df
    
    def standardize_column_name(self, col_name: str) -> str:
        """Standardize column names"""
        # Remove special characters and normalize
        clean_name = re.sub(r'[^\w\s]', '_', str(col_name))
        clean_name = re.sub(r'\s+', '_', clean_name)
        return clean_name.lower().strip('_')
    
    def generate_sql_query(self, question: str, schema_info: Dict[str, Any]) -> str:
        """Generate SQL query based on natural language question"""
        
        # Use enhanced query processor for better results
        try:
            query = self.enhanced_processor.generate_advanced_query(question, schema_info)
            return query
        except Exception as e:
            logger.error(f"Enhanced processor failed: {e}, falling back to simple generator")
            # Fallback to simple query generation
            query = self.simple_query_generator(question, schema_info)
            return query
    
    def create_schema_description(self, schema_info: Dict[str, Any]) -> str:
        """Create a human-readable schema description"""
        description = "Database Schema:\n"
        for table_name, table_info in schema_info.items():
            description += f"\nTable: {table_name}\n"
            description += "Columns:\n"
            for col in table_info["columns"]:
                description += f"  - {col['name']} ({col['type']})\n"
            
            if table_info["sample_data"]:
                description += "Sample data:\n"
                for i, row in enumerate(table_info["sample_data"][:2]):
                    description += f"  Row {i+1}: {row}\n"
        
        return description
    
    def simple_query_generator(self, question: str, schema_info: Dict[str, Any]) -> str:
        """Simple rule-based query generation (fallback when no OpenAI)"""
        question_lower = question.lower()
        
        # Get all table names
        tables = list(schema_info.keys())
        
        # Simple pattern matching for common queries
        if "revenue" in question_lower or "sales" in question_lower:
            for table in tables:
                cols = [col["name"].lower() for col in schema_info[table]["columns"]]
                if any(term in " ".join(cols) for term in ["revenue", "sales", "amount", "total"]):
                    revenue_col = next((col["name"] for col in schema_info[table]["columns"] 
                                      if any(term in col["name"].lower() for term in ["revenue", "sales", "amount", "total"])), None)
                    if revenue_col:
                        return f"SELECT SUM({revenue_col}) as total_revenue FROM {table}"
        
        if "count" in question_lower or "how many" in question_lower:
            main_table = tables[0] if tables else "table"
            return f"SELECT COUNT(*) as count FROM {main_table}"
        
        if "average" in question_lower or "avg" in question_lower:
            for table in tables:
                numeric_cols = [col["name"] for col in schema_info[table]["columns"] 
                              if "int" in str(col["type"]).lower() or "float" in str(col["type"]).lower() or "numeric" in str(col["type"]).lower()]
                if numeric_cols:
                    return f"SELECT AVG({numeric_cols[0]}) as average FROM {table}"
        
        # Default query
        main_table = tables[0] if tables else "table"
        return f"SELECT * FROM {main_table} LIMIT 10"
    
    def execute_query(self, query: str) -> pd.DataFrame:
        """Execute SQL query and return DataFrame"""
        try:
            with self.get_db_connection() as conn:
                df = pd.read_sql_query(query, conn)
                return self.clean_column_names(df)
        except Exception as e:
            logger.error(f"Error executing query: {e}")
            raise HTTPException(status_code=400, detail=f"Query execution failed: {str(e)}")
    
    def generate_visualizations(self, df: pd.DataFrame, question: str) -> List[Dict[str, Any]]:
        """Generate appropriate visualizations based on data and question"""
        charts = []
        
        if df.empty:
            return charts
        
        try:
            # Determine chart type based on data and question
            numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
            categorical_cols = df.select_dtypes(include=['object']).columns.tolist()
            
            question_lower = question.lower()
            
            # Bar chart for categorical data with numeric values
            if len(categorical_cols) >= 1 and len(numeric_cols) >= 1 and len(df) <= 20:
                fig = px.bar(df, x=categorical_cols[0], y=numeric_cols[0], 
                           title=f"{numeric_cols[0]} by {categorical_cols[0]}")
                charts.append({
                    "type": "bar",
                    "data": fig.to_json(),
                    "title": f"{numeric_cols[0]} by {categorical_cols[0]}"
                })
            
            # Line chart for time series or trends
            if "trend" in question_lower or "over time" in question_lower:
                if len(numeric_cols) >= 1:
                    fig = px.line(df, x=df.index, y=numeric_cols[0], 
                                title=f"{numeric_cols[0]} Trend")
                    charts.append({
                        "type": "line",
                        "data": fig.to_json(),
                        "title": f"{numeric_cols[0]} Trend"
                    })
            
            # Pie chart for distributions
            if len(categorical_cols) >= 1 and len(df) <= 10:
                value_counts = df[categorical_cols[0]].value_counts()
                fig = px.pie(values=value_counts.values, names=value_counts.index,
                           title=f"Distribution of {categorical_cols[0]}")
                charts.append({
                    "type": "pie",
                    "data": fig.to_json(),
                    "title": f"Distribution of {categorical_cols[0]}"
                })
            
            # Histogram for numeric distributions
            if len(numeric_cols) >= 1 and "distribution" in question_lower:
                fig = px.histogram(df, x=numeric_cols[0], 
                                 title=f"Distribution of {numeric_cols[0]}")
                charts.append({
                    "type": "histogram",
                    "data": fig.to_json(),
                    "title": f"Distribution of {numeric_cols[0]}"
                })
        
        except Exception as e:
            logger.error(f"Error generating visualizations: {e}")
        
        return charts
    
    def generate_natural_language_response(self, question: str, df: pd.DataFrame, 
                                         query: str) -> str:
        """Generate natural language response based on query results"""
        
        if df.empty:
            return "No data was found matching your query."
        
        # Basic response generation
        response = f"Based on your question '{question}', I executed the following SQL query:\n\n"
        response += f"```sql\n{query}\n```\n\n"
        
        # Analyze results
        row_count = len(df)
        col_count = len(df.columns)
        
        response += f"The query returned {row_count} rows and {col_count} columns.\n\n"
        
        # Add insights based on data
        numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
        
        if numeric_cols:
            for col in numeric_cols[:2]:  # Limit to first 2 numeric columns
                mean_val = df[col].mean()
                max_val = df[col].max()
                min_val = df[col].min()
                response += f"For {col}: Average = {mean_val:.2f}, Max = {max_val}, Min = {min_val}\n"
        
        response += f"\nThe complete dataset is displayed in the table below, along with relevant visualizations."
        
        return response
    
    async def process_question(self, question: str) -> QueryResponse:
        """Main method to process natural language questions"""
        try:
            # Analyze database schema
            schema_info = self.analyze_database_schema()
            
            # Generate SQL query
            sql_query = self.generate_sql_query(question, schema_info)
            
            # Execute query
            df = self.execute_query(sql_query)
            
            # Generate visualizations
            charts = self.generate_visualizations(df, question)
            
            # Generate natural language response
            answer = self.generate_natural_language_response(question, df, sql_query)
            
            # Prepare response
            return QueryResponse(
                answer=answer,
                sql_query=sql_query,
                data=df.to_dict('records'),
                charts=charts,
                metadata={
                    "row_count": len(df),
                    "column_count": len(df.columns),
                    "columns": df.columns.tolist(),
                    "execution_time": datetime.now().isoformat()
                }
            )
        
        except Exception as e:
            logger.error(f"Error processing question: {e}")
            raise HTTPException(status_code=500, detail=f"Error processing question: {str(e)}")

# Initialize the AI agent
agent = AIDataAgent()

@app.get("/")
async def root():
    return {"message": "AI Data Agent API is running"}

@app.post("/query", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    """Process a natural language query"""
    return await agent.process_question(request.question)

@app.get("/schema")
async def get_database_schema():
    """Get database schema information"""
    return agent.analyze_database_schema()

@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)