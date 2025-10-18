import json
import time
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.utils import PlotlyJSONEncoder
from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from .models import Dataset, QueryHistory
import re


def index(request):
    """Main dashboard view"""
    datasets = Dataset.objects.all().order_by('-uploaded_at')
    return render(request, 'visualization/index.html', {'datasets': datasets})


@csrf_exempt
@require_http_methods(["POST"])
def upload_dataset(request):
    """Handle CSV file upload"""
    try:
        file = request.FILES.get('file')
        if not file:
            return JsonResponse({'error': 'No file provided'}, status=400)
        
        # Read CSV file
        df = pd.read_csv(file)
        
        # Create dataset record
        dataset = Dataset.objects.create(
            name=file.name,
            file=file
        )
        
        # Store data preview and columns
        dataset.data_preview = df.head(10).to_dict('records')
        dataset.columns = list(df.columns)
        dataset.save()
        
        return JsonResponse({
            'success': True,
            'dataset_id': dataset.id,
            'preview': dataset.data_preview,
            'columns': dataset.columns
        })
    
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def process_query(request):
    """Process text query and return results"""
    try:
        data = json.loads(request.body)
        dataset_id = data.get('dataset_id')
        query_text = data.get('query_text')
        chart_type = data.get('chart_type', 'bar')
        
        if not dataset_id or not query_text:
            return JsonResponse({'error': 'Missing required parameters'}, status=400)
        
        dataset = get_object_or_404(Dataset, id=dataset_id)
        
        # Read the CSV file
        df = pd.read_csv(dataset.file.path)
        
        start_time = time.time()
        
        # Process the query
        results, sql_query, chart_data = process_natural_language_query(df, query_text)
        
        execution_time = (time.time() - start_time) * 1000  # Convert to milliseconds
        
        # Save query history
        query_history = QueryHistory.objects.create(
            dataset=dataset,
            query_text=query_text,
            generated_sql=sql_query,
            results=results,
            execution_time=execution_time,
            chart_data=chart_data,
            chart_type=chart_type
        )
        
        return JsonResponse({
            'success': True,
            'results': results,
            'sql_query': sql_query,
            'execution_time': execution_time,
            'chart_data': chart_data,
            'query_id': query_history.id
        })
    
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


def process_natural_language_query(df, query_text):
    """Process natural language query and return filtered data"""
    query_lower = query_text.lower()
    filtered_df = df.copy()
    sql_query = "SELECT * FROM dataset"
    
    # Gender filter
    if 'female' in query_lower:
        if 'gender' in df.columns:
            filtered_df = filtered_df[filtered_df['gender'].str.lower() == 'female']
            sql_query += " WHERE gender='Female'"
    elif 'male' in query_lower:
        if 'gender' in df.columns:
            filtered_df = filtered_df[filtered_df['gender'].str.lower() == 'male']
            sql_query += " WHERE gender='Male'"
    
    # Process different types of queries
    results = []
    chart_data = []
    
    if 'number of' in query_lower or 'count' in query_lower:
        # Count query
        count = len(filtered_df)
        results = [{'Count': count}]
        chart_data = [{'name': 'Count', 'value': count}]
        sql_query = f"SELECT COUNT(*) FROM dataset WHERE {sql_query.split('WHERE')[1] if 'WHERE' in sql_query else '1=1'}"
    
    elif 'sum of' in query_lower:
        # Sum query
        match = re.search(r'sum of (\w+)', query_lower)
        if match:
            column = match.group(1)
            if column in df.columns:
                total = filtered_df[column].sum()
                results = [{column: total}]
                chart_data = [{'name': column, 'value': total}]
                sql_query = f"SELECT SUM({column}) FROM dataset WHERE {sql_query.split('WHERE')[1] if 'WHERE' in sql_query else '1=1'}"
    
    elif 'average of' in query_lower or 'avg of' in query_lower:
        # Average query
        match = re.search(r'(?:average of|avg of) (\w+)', query_lower)
        if match:
            column = match.group(1)
            if column in df.columns:
                avg = filtered_df[column].mean()
                results = [{column: round(avg, 2)}]
                chart_data = [{'name': column, 'value': round(avg, 2)}]
                sql_query = f"SELECT AVG({column}) FROM dataset WHERE {sql_query.split('WHERE')[1] if 'WHERE' in sql_query else '1=1'}"
    
    else:
        # Show filtered data
        results = filtered_df.to_dict('records')
        # Prepare chart data for numeric columns
        numeric_columns = filtered_df.select_dtypes(include=['number']).columns
        if len(numeric_columns) > 0 and len(filtered_df) > 0:
            chart_data = []
            for idx, row in filtered_df.iterrows():
                chart_item = {'name': f'Row {idx + 1}'}
                for col in numeric_columns:
                    chart_item[col] = row[col]
                chart_data.append(chart_item)
    
    return results, sql_query, chart_data


def get_query_history(request, dataset_id):
    """Get query history for a dataset"""
    dataset = get_object_or_404(Dataset, id=dataset_id)
    queries = QueryHistory.objects.filter(dataset=dataset).order_by('-created_at')
    
    history_data = []
    for query in queries:
        history_data.append({
            'id': query.id,
            'query_text': query.query_text,
            'generated_sql': query.generated_sql,
            'execution_time': query.execution_time,
            'created_at': query.created_at.isoformat(),
            'chart_type': query.chart_type
        })
    
    return JsonResponse({'queries': history_data})


def get_dataset_schema(request, dataset_id):
    """Get dataset schema information"""
    dataset = get_object_or_404(Dataset, id=dataset_id)
    
    # Read the CSV to get column information
    df = pd.read_csv(dataset.file.path)
    
    schema = {
        'columns': list(df.columns),
        'dtypes': df.dtypes.to_dict(),
        'shape': df.shape,
        'preview': df.head(5).to_dict('records')
    }
    
    return JsonResponse(schema)


def history_view(request):
    """History page showing all query history"""
    datasets = Dataset.objects.all().order_by('-uploaded_at')
    all_queries = QueryHistory.objects.all().order_by('-created_at')
    
    return render(request, 'visualization/history.html', {
        'datasets': datasets,
        'queries': all_queries
    })


def schema_view(request):
    """Database schema page showing all datasets and their schemas"""
    datasets = Dataset.objects.all().order_by('-uploaded_at')
    
    return render(request, 'visualization/schema.html', {
        'datasets': datasets
    })
