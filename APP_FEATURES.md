# Databricks App - Complete Feature Guide

## 🎯 Application Overview

The Fraud Detection App is a comprehensive, interactive web application built with Streamlit that provides real-time fraud detection capabilities for Italian gas distribution data.

---

## 📱 Page-by-Page Features

### 1. 🏠 Dashboard (Home Page)

**Purpose**: High-level overview of fraud detection metrics and visualizations

#### Key Metrics (Top Row)
- **Total Records**: Number of PDR records analyzed
- **Predicted Frauds**: Count and percentage of detected frauds
- **Actual Frauds**: Ground truth comparison
- **Model Accuracy**: Real-time accuracy calculation

#### Visualizations

**Fraud Distribution Pie Chart**
- Visual breakdown of fraud vs non-fraud cases
- Interactive: Click slices to filter
- Color-coded: Green (safe) / Red (fraud)

**Fraud Probability Histogram**
- Distribution of fraud probability scores (0-1)
- 50 bins for detailed distribution
- Helps identify risk concentration

**Regional Analysis Bar Chart**
- Top 10 regions by fraud rate
- Sorted by fraud percentage
- Color intensity shows risk level
- Rotated labels for readability

**Geographic Map (Interactive)**
- OpenStreetMap integration
- Plot all PDR locations by lat/lon
- Color-coded markers:
  - 🟢 Green = Non-fraud
  - 🔴 Red = Fraud
- Zoom, pan, click for details
- Hover shows: Region, City, Fraud Probability

**High-Risk Cases Table**
- Top 10 highest fraud probabilities
- Columns shown:
  - OBJECTID (unique identifier)
  - Region and City
  - User Type
  - Annual Consumption
  - Fraud Probability
  - Prediction vs Actual
- Sortable columns
- Full-width display

---

### 2. 📊 Data Explorer

**Purpose**: Deep dive into raw data with filtering and export capabilities

#### Filter Controls (Top Section)
1. **Region Filter**: Dropdown with all regions + "All" option
2. **User Type Filter**: DOMESTICO, BUSINESS, PA, or All
3. **Fraud Status Filter**: All / Fraud Only / Non-Fraud Only

#### Data Display
- Full interactive dataframe
- 400px height with scrolling
- All 14 original columns visible
- Real-time filtering applied
- Status indicator showing record count

#### Export Functionality
- **Download Button**: 📥 Download Filtered Data (CSV)
- Filename includes timestamp
- Preserves all columns and filters
- Instant download to browser

#### Summary Statistics

**Numeric Statistics Panel**
- Statistical summary of:
  - Annual consumption (Smc)
  - Fraud probability
- Shows: count, mean, std, min, 25%, 50%, 75%, max

**Categorical Distribution Panel**
- Region value counts
- Top 10 regions by frequency
- Helps identify data concentration

---

### 3. 🔮 Predict Fraud

**Purpose**: Make predictions on new PDR data (single or batch)

#### Tab 1: Single Prediction

**Input Form** (Two Columns)

Left Column:
- **Latitude**: 36.0 - 47.0 (Italian territory)
- **Longitude**: 6.0 - 19.0 (Italian territory)
- **Annual Consumption**: 0 - 100,000 Smc
- **Pre-calculated Fraud Probability**: 0.0 - 1.0 slider

Right Column:
- **Region**: Dropdown (all 20 regions)
- **Distributor**: Dropdown (4 distributors)
- **User Type**: DOMESTICO, BUSINESS, PA
- **Contract Status**: ATTIVO, CESSATO, SOSPESO

Additional:
- **Activation Date**: Date picker
- **City**: Dropdown (111 cities)

**Prediction Button**: 🔍 Predict Fraud (Primary CTA)

**Results Display** (After Prediction)

Three-Column Layout:
1. **Detection Result**:
   - ⚠️ FRAUD DETECTED (Red alert box) OR
   - ✅ NO FRAUD DETECTED (Green alert box)

2. **Fraud Probability**: 
   - Percentage metric (e.g., 73.45%)
   - Large, prominent display

3. **Risk Level**:
   - 🔴 HIGH (>70%)
   - 🟡 MEDIUM (30-70%)
   - 🟢 LOW (<30%)

**Recommendation Panel**:
- If Fraud:
  - Action checklist (investigate, review, contact, check)
  - Red warning styling
- If Non-Fraud:
  - Status confirmation
  - Monitoring recommendations
  - Green success styling

#### Tab 2: Batch Prediction

**Upload Interface**:
- File uploader for CSV
- Accepts only .csv files
- Shows file preview (first 5 rows)
- Record count display

**Required CSV Columns**:
- lat, lon
- consumo_annuo_smc
- probabilita_frode
- regione, distributore, tipologia_utenza
- stato_contratto, city
- data_attivazione

**Batch Processing**:
- **Button**: 🔮 Run Batch Prediction
- Progress spinner during processing
- Success message with fraud count
- Full results dataframe display

**Results Export**:
- Added columns: `predicted_fraud`, `fraud_probability`
- Download button for results CSV
- Timestamped filename

---

### 4. 📈 Analytics

**Purpose**: Advanced analysis of fraud patterns and trends

#### Time Series Analysis
- **Chart**: Line graph of fraud trends over time
- **X-axis**: Activation month (chronological)
- **Y-axis**: Fraud rate percentage
- **Features**: Markers on data points, hover details
- **Insight**: Identify seasonal patterns or trends

#### Consumption vs Fraud Scatter Plot
- **X-axis**: Annual consumption (Smc)
- **Y-axis**: Fraud probability
- **Color**: Prediction (Green = Non-fraud, Red = Fraud)
- **Hover**: Shows region and user type
- **Insight**: Correlation between consumption and fraud

#### Fraud by User Type Bar Chart
- **Categories**: DOMESTICO, BUSINESS, PA
- **Metric**: Fraud rate percentage
- **Color**: Heat map (darker = higher rate)
- **Insight**: Which user types are higher risk

#### Contract Status Analysis Bar Chart
- **Categories**: ATTIVO, CESSATO, SOSPESO
- **Metric**: Fraud rate percentage
- **Color**: Red intensity scale
- **Insight**: Fraud patterns by contract lifecycle

---

### 5. ℹ️ Model Info

**Purpose**: Comprehensive model documentation and transparency

#### Model Details Card (Left Panel)
- Model Type: Random Forest Classifier
- Algorithm description
- Training date
- Dataset information
- Records trained: 50,000
- Features count: 17

#### Performance Metrics Table (Right Panel)
| Metric | Score |
|--------|-------|
| Accuracy | 100% |
| Precision | 100% |
| Recall | 100% |
| F1-Score | 1.0000 |
| ROC-AUC | 1.0000 |

#### Feature Importance Chart
- Horizontal bar chart
- Top 10 features by importance
- Color gradient by importance score
- Features:
  1. probabilita_frode (84.4%)
  2. risk_x_consumption (11.2%)
  3. log_consumo (1.8%)
  4. etc.

#### Complete Feature List
- Table with index and feature name
- All 17 features listed
- Searchable and scrollable

#### Documentation Section
- **How the Model Works**: 5-step process explanation
- **Key Features**: Detailed feature descriptions
- **Usage Guidelines**: Risk threshold interpretations
  - High risk (>70%): Immediate investigation
  - Medium risk (30-70%): Close monitoring  
  - Low risk (<30%): Standard monitoring

---

## ⚙️ Sidebar Features

### Navigation Menu
- Radio button selection
- 5 pages with emojis:
  - 🏠 Dashboard
  - 📊 Data Explorer
  - 🔮 Predict Fraud
  - 📈 Analytics
  - ℹ️ Model Info

### Data Settings
- **Records to Load Slider**: 100 - 10,000
- Step size: 100
- Default: 1,000
- Real-time data refresh on change

### About Section
- App name and description
- Dataset information
- Model type
- Accuracy display
- Version information

---

## 🎨 Design Features

### Color Scheme
- **Primary**: Blue (#1F77B4)
- **Success**: Green (#00cc00)
- **Warning**: Yellow/Orange
- **Danger**: Red (#ff4b4b)
- **Background**: Light gray (#f0f2f6)

### Custom Styling
- Rounded corners (0.5rem)
- Consistent padding (1rem)
- Professional card layouts
- Responsive design
- Mobile-friendly

### Typography
- Main header: 3rem bold
- Section headers: Clear hierarchy
- Readable fonts throughout
- Proper spacing

---

## 🚀 Performance Features

### Caching Strategy
- **@st.cache_resource**: Model loading (never expires)
- **@st.cache_data**: Data loading (1 hour TTL)
- **@st.cache_data**: Databricks connection pooling
- Result: Fast page loads, minimal API calls

### Data Loading
- Configurable limits (100-10K records)
- Lazy loading on navigation
- Progress indicators
- Error handling

### Visualization Performance
- Plotly for interactive charts
- WebGL acceleration on maps
- Responsive resizing
- Efficient rendering

---

## 🔒 Security Features

### Environment Variables
- Credentials loaded from .env
- Never exposed in UI
- Secure connection handling

### Data Privacy
- Local processing only
- No external data transmission
- Secure Databricks SSL connection

### Access Control
- Ready for Databricks auth integration
- User permissions via Databricks
- Audit logging capability

---

## 📊 Data Flow

1. **User Opens App** → Load cached model
2. **Navigate to Page** → Load required data (cached)
3. **Apply Filters** → Re-render views
4. **Make Prediction** → Process through model pipeline
5. **View Results** → Interactive visualizations
6. **Export Data** → Download to local machine

---

## 🎯 Use Cases

### 1. Real-Time Monitoring
- Analysts open Dashboard daily
- Review high-risk cases
- Monitor fraud trends
- Export suspicious cases

### 2. Investigation Workflow
- Investigator enters PDR details
- Gets instant fraud assessment
- Receives action recommendations
- Documents findings

### 3. Batch Processing
- Upload monthly data file
- Run predictions on all records
- Download results for reporting
- Integrate with other systems

### 4. Executive Reporting
- View analytics trends
- Generate visual reports
- Track model performance
- Monitor fraud rates by region

### 5. Model Validation
- Review model information
- Check feature importance
- Validate predictions against ground truth
- Assess accuracy metrics

---

## 📈 Metrics Tracked

### Business Metrics
- Total frauds detected
- Fraud rate by region
- High-risk case count
- Trend over time

### Model Metrics
- Prediction accuracy
- Precision and recall
- ROC-AUC score
- Feature importance

### Usage Metrics (Can Add)
- Daily active users
- Predictions per day
- Most used features
- Export frequency

---

## 🔄 Future Enhancements

### Planned Features
1. **User Authentication**: Role-based access
2. **Alert System**: Email notifications for high-risk cases
3. **Model Comparison**: A/B test different models
4. **Custom Dashboards**: User-configurable views
5. **API Integration**: REST API for external systems
6. **Mobile App**: Native mobile version
7. **Real-time Updates**: WebSocket for live data
8. **Advanced Filters**: More complex query builder
9. **Report Generator**: PDF/Excel export
10. **MLOps Integration**: Model monitoring and retraining

### Scalability Improvements
- Pagination for large datasets
- Asynchronous processing
- Distributed computing
- Caching optimization

---

## 🎓 Training Resources

### For End Users
- Quick start guide (QUICKSTART_APP.md)
- Video tutorials (to be created)
- FAQ section
- Help tooltips in app

### For Developers
- Code documentation
- Deployment guide
- API reference
- Architecture diagram

---

## 📞 Support Channels

1. **In-App Help**: Tooltips and info boxes
2. **Documentation**: Comprehensive guides
3. **Error Messages**: Clear, actionable
4. **Logs**: Detailed for debugging

---

This application provides a complete, production-ready fraud detection system with enterprise-grade features, intuitive UI, and robust performance.
