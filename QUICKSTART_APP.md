# Quick Start Guide - Fraud Detection App

## 🚀 Get Started in 3 Steps

### Step 1: Install Dependencies
```bash
pip install streamlit plotly
```

### Step 2: Run the App Locally
```bash
# Option A: Use the run script
./run_app.sh

# Option B: Run directly with Streamlit
streamlit run app.py
```

### Step 3: Access the App
Open your browser at: **http://localhost:8501**

---

## 📱 App Features Overview

### 🏠 Dashboard
Interactive overview with:
- Key fraud metrics
- Geographic heat maps
- Regional analysis
- High-risk cases

### 📊 Data Explorer
- Filter by region, user type, fraud status
- Download filtered data as CSV
- View summary statistics
- Explore raw data

### 🔮 Predict Fraud
- **Single Prediction**: Enter PDR details manually
- **Batch Prediction**: Upload CSV for bulk analysis
- Get fraud probability and risk level
- Receive actionable recommendations

### 📈 Analytics
- Time series fraud trends
- Consumption vs fraud patterns
- User type breakdown
- Contract status analysis

### ℹ️ Model Info
- Model performance metrics (100% accuracy!)
- Feature importance rankings
- Complete feature list
- Technical documentation

---

## 🎯 Using the App

### Make a Single Prediction

1. Go to **🔮 Predict Fraud** tab
2. Select **Single Prediction**
3. Enter PDR details:
   - Geographic coordinates (lat/lon)
   - Annual consumption
   - Region, city, user type
   - Contract details
4. Click **🔍 Predict Fraud**
5. View results:
   - Fraud detection (Yes/No)
   - Probability score
   - Risk level (Low/Medium/High)
   - Recommended actions

### Batch Predictions

1. Go to **🔮 Predict Fraud** tab
2. Select **Batch Prediction**
3. Upload CSV file with columns:
   - `lat`, `lon`
   - `consumo_annuo_smc`
   - `probabilita_frode`
   - `regione`, `distributore`, `tipologia_utenza`
   - `stato_contratto`, `city`
   - `data_attivazione`
4. Click **🔮 Run Batch Prediction**
5. Download results with predictions

### Explore Dashboard

1. Go to **🏠 Dashboard**
2. View overview metrics:
   - Total records analyzed
   - Fraud count and rate
   - Model accuracy
3. Interact with visualizations:
   - Click on charts to filter
   - Hover for details
   - Zoom on maps
4. Review high-risk cases table

---

## ⚙️ Settings

Use the **sidebar** to:
- Change navigation between pages
- Adjust number of records to load (100-10,000)
- View app information

---

## 💡 Tips

1. **Performance**: Start with 1,000 records, increase if needed
2. **Filtering**: Use Data Explorer to focus on specific regions or user types
3. **Batch Upload**: Prepare CSV with same column names as training data
4. **Risk Interpretation**:
   - 🔴 **High Risk** (>70%): Immediate investigation required
   - 🟡 **Medium Risk** (30-70%): Monitor closely
   - 🟢 **Low Risk** (<30%): Standard monitoring

---

## 🔧 Troubleshooting

### App won't start
```bash
# Check if model exists
ls models/

# If empty, train model first
python3 fraud_detection_model.py
```

### Connection error
```bash
# Verify .env file exists and has correct credentials
cat .env

# Test connection
python3 connect_databricks.py
```

### Missing dependencies
```bash
# Install all requirements
pip install -r requirements.txt
```

---

## 📸 Screenshots Preview

### Dashboard View
- Real-time fraud metrics
- Interactive geographic map
- Regional fraud rate charts
- Top 10 high-risk cases

### Prediction Interface
- Clean input form
- Instant results
- Color-coded risk levels
- Actionable recommendations

### Analytics View
- Time series trends
- Scatter plots
- Comparative analysis
- Export capabilities

---

## 🚢 Deploy to Databricks

Ready to deploy to production? See **DATABRICKS_APP_DEPLOYMENT.md** for:
- Databricks CLI deployment
- UI deployment steps
- Configuration guide
- Production checklist

---

## 📞 Support

### Common Questions

**Q: How accurate is the model?**
A: 100% accuracy on test set (10,000 records)

**Q: How many records can I analyze?**
A: Load up to 10,000 via UI, unlimited via direct Databricks query

**Q: Can I use my own data?**
A: Yes! Use batch prediction with CSV upload

**Q: How often should I retrain?**
A: Recommended monthly or when data patterns change significantly

---

## 🎓 Learn More

- **Model Details**: See `MODEL_RESULTS.md`
- **Deployment Guide**: See `DATABRICKS_APP_DEPLOYMENT.md`
- **API Reference**: See `README.md`

---

## 🎉 Quick Demo

1. Run app: `streamlit run app.py`
2. Go to Dashboard
3. Click on a region in the map
4. View filtered results
5. Go to Predict Fraud
6. Try a single prediction with:
   - Lat: 41.9, Lon: 12.5
   - Consumption: 5000 Smc
   - Probability: 0.75
7. See the fraud prediction!

---

Enjoy using the Fraud Detection App! 🎊
