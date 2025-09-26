import re
import pandas as pd
from typing import Dict, List, Any, Tuple
import logging

logger = logging.getLogger(__name__)

class EnhancedQueryProcessor:
    """Enhanced query processor that can handle complex, vague questions and bad schemas"""
    
    def __init__(self):
        self.query_patterns = {
            'revenue': {
                'keywords': ['revenue', 'sales', 'income', 'earnings', 'money', 'dollars', 'profit'],
                'columns': ['sale_amt_usd', 'revenue', 'sales', 'amount', 'total', 'value'],
                'aggregations': ['SUM', 'AVG', 'MAX', 'MIN']
            },
            'count': {
                'keywords': ['how many', 'count', 'number of', 'total', 'quantity'],
                'columns': ['*'],
                'aggregations': ['COUNT']
            },
            'average': {
                'keywords': ['average', 'avg', 'mean', 'typical'],
                'columns': [],  # Will be determined dynamically
                'aggregations': ['AVG']
            },
            'trend': {
                'keywords': ['trend', 'over time', 'monthly', 'yearly', 'growth', 'change'],
                'columns': ['date', 'time', 'month', 'year'],
                'aggregations': ['SUM', 'AVG', 'COUNT']
            },
            'top': {
                'keywords': ['top', 'best', 'highest', 'maximum', 'most'],
                'columns': [],
                'aggregations': ['MAX', 'ORDER BY']
            },
            'bottom': {
                'keywords': ['bottom', 'worst', 'lowest', 'minimum', 'least'],
                'columns': [],
                'aggregations': ['MIN', 'ORDER BY']
            }
        }
    
    def analyze_question_intent(self, question: str) -> Dict[str, Any]:
        """Analyze the intent and extract key information from the question"""
        question_lower = question.lower()
        
        intent = {
            'primary_intent': 'general',
            'entities': [],
            'time_period': None,
            'aggregation': None,
            'filters': [],
            'limit': None,
            'keywords': []
        }
        
        # Extract keywords
        words = re.findall(r'\b\w+\b', question_lower)
        intent['keywords'] = words
        
        # Determine primary intent
        for pattern_name, pattern_info in self.query_patterns.items():
            if any(keyword in question_lower for keyword in pattern_info['keywords']):
                intent['primary_intent'] = pattern_name
                break
        
        # Extract time periods
        time_patterns = {
            'year': r'\b(20\d{2}|19\d{2})\b',
            'month': r'\b(january|february|march|april|may|june|july|august|september|october|november|december|jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\b',
            'quarter': r'\bq[1-4]\b',
            'recent': r'\b(last|recent|latest|current)\b'
        }
        
        for period_type, pattern in time_patterns.items():
            if re.search(pattern, question_lower):
                intent['time_period'] = period_type
                break
        
        # Extract numbers for limits
        numbers = re.findall(r'\b(\d+)\b', question)
        if numbers and any(word in question_lower for word in ['top', 'bottom', 'first', 'last']):
            intent['limit'] = int(numbers[0])
        
        return intent
    
    def find_relevant_tables(self, intent: Dict[str, Any], schema_info: Dict[str, Any]) -> List[str]:
        """Find the most relevant tables based on question intent"""
        relevant_tables = []
        keywords = intent['keywords']
        
        # Score tables based on keyword matches
        table_scores = {}
        
        for table_name, table_info in schema_info.items():
            score = 0
            
            # Check table name
            table_name_words = re.findall(r'\b\w+\b', table_name.lower())
            for keyword in keywords:
                if keyword in table_name_words:
                    score += 2
            
            # Check column names
            column_names = [col['name'].lower() for col in table_info['columns']]
            for keyword in keywords:
                for col_name in column_names:
                    if keyword in col_name:
                        score += 1
            
            # Check sample data
            if table_info.get('sample_data'):
                sample_text = str(table_info['sample_data']).lower()
                for keyword in keywords:
                    if keyword in sample_text:
                        score += 0.5
            
            table_scores[table_name] = score
        
        # Sort tables by relevance score
        sorted_tables = sorted(table_scores.items(), key=lambda x: x[1], reverse=True)
        
        # Return top tables with score > 0
        relevant_tables = [table for table, score in sorted_tables if score > 0]
        
        # If no tables found, return all tables
        if not relevant_tables:
            relevant_tables = list(schema_info.keys())
        
        return relevant_tables[:3]  # Limit to top 3 tables
    
    def find_relevant_columns(self, intent: Dict[str, Any], table_info: Dict[str, Any]) -> Dict[str, List[str]]:
        """Find relevant columns for the query"""
        columns = {
            'select': [],
            'where': [],
            'group_by': [],
            'order_by': []
        }
        
        keywords = intent['keywords']
        all_columns = table_info['columns']
        
        # Find columns based on intent
        if intent['primary_intent'] == 'revenue':
            # Look for money/amount columns
            money_keywords = ['amt', 'amount', 'revenue', 'sales', 'price', 'cost', 'value', 'total']
            for col in all_columns:
                col_name_lower = col['name'].lower()
                if any(keyword in col_name_lower for keyword in money_keywords):
                    columns['select'].append(col['name'])
        
        elif intent['primary_intent'] == 'count':
            columns['select'].append('*')
        
        elif intent['primary_intent'] in ['average', 'top', 'bottom']:
            # Look for numeric columns
            numeric_types = ['integer', 'real', 'float', 'numeric', 'decimal']
            for col in all_columns:
                col_type_lower = str(col['type']).lower()
                if any(num_type in col_type_lower for num_type in numeric_types):
                    columns['select'].append(col['name'])
        
        # Find date/time columns for grouping and filtering
        date_keywords = ['date', 'time', 'created', 'updated', 'timestamp']
        for col in all_columns:
            col_name_lower = col['name'].lower()
            if any(date_keyword in col_name_lower for date_keyword in date_keywords):
                if intent['time_period']:
                    columns['group_by'].append(col['name'])
                columns['where'].append(col['name'])
        
        # Find categorical columns for grouping
        text_types = ['text', 'varchar', 'char']
        for col in all_columns:
            col_type_lower = str(col['type']).lower()
            col_name_lower = col['name'].lower()
            if any(text_type in col_type_lower for text_type in text_types):
                # Check if column name matches any keywords
                for keyword in keywords:
                    if keyword in col_name_lower and len(col_name_lower) < 20:  # Avoid very long column names
                        columns['group_by'].append(col['name'])
                        break
        
        # Remove duplicates and empty lists
        for key in columns:
            columns[key] = list(set(columns[key]))
        
        return columns
    
    def generate_advanced_query(self, question: str, schema_info: Dict[str, Any]) -> str:
        """Generate advanced SQL query based on natural language question"""
        
        # Analyze question intent
        intent = self.analyze_question_intent(question)
        
        # Find relevant tables
        relevant_tables = self.find_relevant_tables(intent, schema_info)
        
        if not relevant_tables:
            return "SELECT * FROM (SELECT name FROM sqlite_master WHERE type='table') LIMIT 5"
        
        main_table = relevant_tables[0]
        table_info = schema_info[main_table]
        
        # Find relevant columns
        columns = self.find_relevant_columns(intent, table_info)
        
        # Build query components
        query_parts = self.build_query_parts(intent, columns, main_table, table_info)
        
        # Construct final query
        query = self.construct_final_query(query_parts)
        
        return query
    
    def build_query_parts(self, intent: Dict[str, Any], columns: Dict[str, List[str]], 
                         table_name: str, table_info: Dict[str, Any]) -> Dict[str, str]:
        """Build individual parts of the SQL query"""
        
        parts = {
            'select': '',
            'from': table_name,
            'where': '',
            'group_by': '',
            'having': '',
            'order_by': '',
            'limit': ''
        }
        
        # Build SELECT clause
        if intent['primary_intent'] == 'revenue':
            if columns['select']:
                parts['select'] = f"SUM({columns['select'][0]}) as total_revenue"
            else:
                # Fallback: look for any numeric column
                numeric_cols = self.find_numeric_columns(table_info)
                if numeric_cols:
                    parts['select'] = f"SUM({numeric_cols[0]}) as total_amount"
                else:
                    parts['select'] = "COUNT(*) as count"
        
        elif intent['primary_intent'] == 'count':
            parts['select'] = "COUNT(*) as count"
        
        elif intent['primary_intent'] == 'average':
            numeric_cols = self.find_numeric_columns(table_info)
            if numeric_cols:
                parts['select'] = f"AVG({numeric_cols[0]}) as average_value"
            else:
                parts['select'] = "COUNT(*) as count"
        
        elif intent['primary_intent'] == 'top':
            numeric_cols = self.find_numeric_columns(table_info)
            categorical_cols = self.find_categorical_columns(table_info)
            
            if numeric_cols and categorical_cols:
                parts['select'] = f"{categorical_cols[0]}, SUM({numeric_cols[0]}) as total"
                parts['group_by'] = categorical_cols[0]
                parts['order_by'] = f"total DESC"
                if intent['limit']:
                    parts['limit'] = str(intent['limit'])
                else:
                    parts['limit'] = "10"
            else:
                parts['select'] = "*"
                if intent['limit']:
                    parts['limit'] = str(intent['limit'])
        
        elif intent['primary_intent'] == 'bottom':
            numeric_cols = self.find_numeric_columns(table_info)
            categorical_cols = self.find_categorical_columns(table_info)
            
            if numeric_cols and categorical_cols:
                parts['select'] = f"{categorical_cols[0]}, SUM({numeric_cols[0]}) as total"
                parts['group_by'] = categorical_cols[0]
                parts['order_by'] = f"total ASC"
                if intent['limit']:
                    parts['limit'] = str(intent['limit'])
                else:
                    parts['limit'] = "10"
            else:
                parts['select'] = "*"
                if intent['limit']:
                    parts['limit'] = str(intent['limit'])
        
        else:  # general query
            parts['select'] = "*"
            parts['limit'] = "10"
        
        # Add WHERE clause for time filtering
        if intent['time_period'] and columns['where']:
            date_col = columns['where'][0]
            if intent['time_period'] == 'recent':
                parts['where'] = f"{date_col} >= date('now', '-30 days')"
            elif intent['time_period'] == 'year':
                parts['where'] = f"strftime('%Y', {date_col}) = '2023'"
        
        return parts
    
    def find_numeric_columns(self, table_info: Dict[str, Any]) -> List[str]:
        """Find numeric columns in the table"""
        numeric_types = ['integer', 'real', 'float', 'numeric', 'decimal']
        numeric_cols = []
        
        for col in table_info['columns']:
            col_type_lower = str(col['type']).lower()
            if any(num_type in col_type_lower for num_type in numeric_types):
                numeric_cols.append(col['name'])
        
        return numeric_cols
    
    def find_categorical_columns(self, table_info: Dict[str, Any]) -> List[str]:
        """Find categorical (text) columns in the table"""
        text_types = ['text', 'varchar', 'char']
        categorical_cols = []
        
        for col in table_info['columns']:
            col_type_lower = str(col['type']).lower()
            col_name_lower = col['name'].lower()
            if (any(text_type in col_type_lower for text_type in text_types) and 
                len(col_name_lower) < 20 and  # Avoid very long column names
                'id' not in col_name_lower):  # Avoid ID columns
                categorical_cols.append(col['name'])
        
        return categorical_cols
    
    def construct_final_query(self, parts: Dict[str, str]) -> str:
        """Construct the final SQL query from parts"""
        query = f"SELECT {parts['select']} FROM {parts['from']}"
        
        if parts['where']:
            query += f" WHERE {parts['where']}"
        
        if parts['group_by']:
            query += f" GROUP BY {parts['group_by']}"
        
        if parts['having']:
            query += f" HAVING {parts['having']}"
        
        if parts['order_by']:
            query += f" ORDER BY {parts['order_by']}"
        
        if parts['limit']:
            query += f" LIMIT {parts['limit']}"
        
        return query