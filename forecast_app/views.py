from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from django.http import JsonResponse
import pandas as pd
import os
import tempfile
from datetime import datetime
from .models import SupplierData, SupplierAnalysis


def detect_columns(df):
    """
    Detects supplier, item, and delay columns automatically.
    """
    cols = [c.lower() for c in df.columns]

    supplier_col = next((c for c in df.columns if 'supplier' in c.lower()), None)
    item_col = next((c for c in df.columns if 'item' in c.lower() or 'product' in c.lower()), None)
    delay_col = next((c for c in df.columns if 'delay' in c.lower() and '%' in c or 'delay' in c.lower()), None)

    if not supplier_col or not item_col or not delay_col:
        raise ValueError("Unable to detect columns. Ensure the file contains supplier, item, and delay information.")

    return supplier_col, item_col, delay_col


def analyze_suppliers(df):
    supplier_col, item_col, delay_col = detect_columns(df)

    # Convert delay column to numeric if needed
    df[delay_col] = pd.to_numeric(df[delay_col].astype(str).str.replace('%', ''), errors='coerce')

    # Compute best supplier (least delay %) per item
    best_suppliers = (
        df.loc[df.groupby(item_col)[delay_col].idxmin()]
        .reset_index(drop=True)
        .rename(columns={
            supplier_col: 'best_supplier',
            item_col: 'item_name',
            delay_col: 'delay_pct'
        })
    )

    return df, best_suppliers[['item_name', 'best_supplier', 'delay_pct']]


def save_supplier_data(df):
    """Save supplier data to database"""
    # Clear existing data
    SupplierData.objects.all().delete()
    
    for _, row in df.iterrows():
        SupplierData.objects.create(
            order_id=row.get('Order_ID', ''),
            order_date=pd.to_datetime(row.get('Order_Date', '1900-01-01')).date(),
            supplier=row.get('Supplier', ''),
            item=row.get('Item', ''),
            quantity=int(row.get('Quantity', 0)),
            distance_km=float(row.get('Distance_km', 0)),
            expected_delivery_days=int(row.get('Expected_Delivery_Days', 0)),
            delay_percentage=float(row.get('Delay_Percentage', 0)),
            delay_days=float(row.get('Delay_Days', 0)),
            on_time_delivery=bool(row.get('On_Time_Delivery', False)),
            month=int(row.get('Month', 0)),
            quarter=int(row.get('Quarter', 0))
        )


def save_analysis_results(best_suppliers_df):
    """Save analysis results to database"""
    # Clear existing analysis
    SupplierAnalysis.objects.all().delete()
    
    for _, row in best_suppliers_df.iterrows():
        SupplierAnalysis.objects.create(
            item_name=row['item_name'],
            best_supplier=row['best_supplier'],
            delay_pct=row['delay_pct']
        )


def index(request):
    """Main view for the forecast application"""
    suppliers_data = None
    best_suppliers_data = None
    error_msg = None

    if request.method == 'POST':
        try:
            uploaded_file = request.FILES.get('file')
            if not uploaded_file:
                error_msg = "No file selected."
            else:
                # Save uploaded file temporarily
                with tempfile.NamedTemporaryFile(delete=False, suffix='.csv') as tmp_file:
                    for chunk in uploaded_file.chunks():
                        tmp_file.write(chunk)
                    tmp_file_path = tmp_file.name

                # Read and process the CSV
                df = pd.read_csv(tmp_file_path)
                df, best_suppliers = analyze_suppliers(df)
                
                # Save to database
                save_supplier_data(df)
                save_analysis_results(best_suppliers)
                
                # Get data for display
                suppliers_data = SupplierData.objects.all()[:100]  # Limit for display
                best_suppliers_data = SupplierAnalysis.objects.all()
                
                # Clean up temporary file
                os.unlink(tmp_file_path)
                
                messages.success(request, f"Successfully processed {len(df)} records and found {len(best_suppliers)} optimal supplier recommendations.")
                
        except Exception as e:
            error_msg = str(e)
            messages.error(request, f"Error processing file: {error_msg}")

    # If no POST request or error, get existing data
    if not suppliers_data:
        suppliers_data = SupplierData.objects.all()[:100]
    if not best_suppliers_data:
        best_suppliers_data = SupplierAnalysis.objects.all()

    context = {
        'suppliers': suppliers_data,
        'best_suppliers': best_suppliers_data,
        'error_msg': error_msg,
    }
    
    return render(request, 'forecast_app/index.html', context)
