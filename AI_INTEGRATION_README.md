# Supply Chain AI Integration

This document explains how to use the integrated AI tools in the Supply Chain Portal.

## 🚀 Quick Start

### Option 1: Batch File (Windows)
```bash
# Double-click the batch file
start_all_services.bat
```

### Option 2: Python Script (Cross-platform)
```bash
python start_services.py
```

### Option 3: Manual Start
```bash
# Terminal 1 - Main Supply Chain (Port 8000)
cd "G:\College Projects\try projects\HTF-I01"
python manage.py runserver 8000

# Terminal 2 - Forecast Service (Port 8001)
cd "G:\College Projects\try projects\HTF-I01\forecast 4am"
python manage.py runserver 8001

# Terminal 3 - Voice Query AI (Port 8002)
cd "G:\College Projects\try projects\HTF-I01\voicequery-ai"
python manage.py runserver 8002
```

## 🔗 Service URLs

| Service | URL | Description |
|---------|-----|-------------|
| **Main Supply Chain** | http://127.0.0.1:8000 | Primary dashboard with integrated AI tools |
| **Forecast Service** | http://127.0.0.1:8001 | Supplier delay forecasting and analysis |
| **Voice Query AI** | http://127.0.0.1:8002 | Text-to-visualization and data analysis |

## 🎯 How to Use

### 1. Access AI Tools from Manufacturer Dashboard

1. **Login** to the Supply Chain Portal as a manufacturer
2. **Navigate** to the Manufacturer Dashboard
3. **Find** the "AI & Analytics Tools" section
4. **Click** on either:
   - **Supplier Delay Forecast** - Opens forecast service in new tab
   - **Voice Query AI** - Opens visualization service in new tab

### 2. Supplier Delay Forecast

**Purpose**: Analyze supplier performance and predict delivery delays

**Features**:
- Upload CSV files with supplier delay data
- Automatic analysis of supplier performance
- Visual recommendations for best suppliers
- Historical delay tracking

**Usage**:
1. Click "Supplier Delay Forecast" button
2. Upload your supplier data CSV file
3. View analysis results and recommendations
4. Export results for decision making

**CSV Format Required**:
```csv
Order_ID,Order_Date,Supplier,Item,Quantity,Distance_km,Expected_Delivery_Days,Delay_Percentage,Delay_Days,On_Time_Delivery,Month,Quarter
```

### 3. Voice Query AI (Text-to-Visualization)

**Purpose**: Convert natural language queries into data visualizations

**Features**:
- Upload CSV datasets
- Natural language query processing
- Interactive visualizations (bar, line, pie charts)
- Query history tracking
- Real-time data analysis

**Usage**:
1. Click "Voice Query AI" button
2. Upload your dataset CSV file
3. Enter natural language queries like:
   - "show me all females"
   - "sum of salary"
   - "average of age"
   - "count of records"
4. View generated charts and analysis

**Example Queries**:
- "Show me all employees with salary above 50000"
- "What is the average age by department?"
- "Count of records by category"
- "Sum of sales by month"

## 🔧 Technical Details

### Integration Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Supply Chain Portal                      │
│                     (Port 8000)                             │
│  ┌─────────────────────────────────────────────────────────┐│
│  │              Manufacturer Dashboard                     ││
│  │  ┌─────────────────┐  ┌─────────────────────────────────┐ ││
│  │  │   Forecast      │  │      Voice Query AI            │ ││
│  │  │   Button        │  │      Button                    │ ││
│  │  └─────────────────┘  └─────────────────────────────────┘ ││
│  └─────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────┘
           │                              │
           ▼                              ▼
┌─────────────────────┐    ┌─────────────────────────────────┐
│   Forecast Service  │    │     Voice Query AI Service     │
│    (Port 8001)      │    │        (Port 8002)             │
│                     │    │                                 │
│ • CSV Upload        │    │ • CSV Upload                    │
│ • Delay Analysis    │    │ • Natural Language Processing   │
│ • Supplier Ranking  │    │ • Data Visualization           │
│ • Performance Metrics│   │ • Interactive Charts           │
└─────────────────────┘    └─────────────────────────────────┘
```

### Service Dependencies

**Forecast Service**:
- Django 4.2+
- pandas
- matplotlib
- CSV file processing

**Voice Query AI Service**:
- Django 4.2+
- pandas
- plotly
- matplotlib
- Natural language processing

## 🛠️ Troubleshooting

### Common Issues

1. **Services won't start**:
   - Check if ports 8000, 8001, 8002 are available
   - Ensure all dependencies are installed
   - Verify file paths are correct

2. **Buttons don't work**:
   - Ensure all services are running
   - Check browser popup blockers
   - Verify URLs are accessible

3. **CSV upload fails**:
   - Check CSV format matches requirements
   - Ensure file size is reasonable
   - Verify column names contain required keywords

### Port Conflicts

If you have port conflicts, you can change the ports:

1. **Edit the dashboard template**:
   ```html
   <!-- Change these URLs in manufacturer/templates/manufacturer/dashboard.html -->
   <a href="http://127.0.0.1:8001/" target="_blank">  <!-- Forecast -->
   <a href="http://127.0.0.1:8002/" target="_blank">  <!-- Voice Query AI -->
   ```

2. **Update service startup commands**:
   ```bash
   python manage.py runserver 8001  # Forecast
   python manage.py runserver 8002  # Voice Query AI
   ```

## 📊 Data Requirements

### Forecast Service CSV Format
Required columns (case-insensitive):
- **Supplier**: Column name containing "supplier"
- **Item/Product**: Column name containing "item" or "product"  
- **Delay Percentage**: Column name containing "delay" and "%"

### Voice Query AI CSV Format
- Any CSV file with structured data
- First row should contain column headers
- Data should be in standard CSV format

## 🎉 Benefits

### For Manufacturers
- **Predictive Analytics**: Forecast supplier delays before they happen
- **Data Visualization**: Convert complex data into easy-to-understand charts
- **Decision Support**: Make informed supplier selection decisions
- **Performance Tracking**: Monitor supplier performance over time

### For Supply Chain Optimization
- **Risk Mitigation**: Identify potential delays early
- **Cost Reduction**: Choose reliable suppliers
- **Efficiency Improvement**: Streamline supplier selection process
- **Data-Driven Decisions**: Use analytics for better planning

## 🔮 Future Enhancements

- **Real-time Integration**: Direct data sync between services
- **Advanced ML Models**: More sophisticated forecasting algorithms
- **Voice Input**: Actual voice-to-text query processing
- **Mobile App**: Mobile-friendly interfaces
- **API Integration**: RESTful APIs for external system integration
