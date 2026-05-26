# Databricks MED Vibe Coding App

Building a Fraud Detection System Databricks App using Vibecoding <BR>
YouTube Video: https://www.youtube.com/watch?v=14oNfoAYcoY<BR>

[![Building a Fraud Detection System Databricks App using Vibecoding](https://img.youtube.com/vi/14oNfoAYcoY/maxresdefault.jpg)](https://www.youtube.com/watch?v=14oNfoAYcoY)



## Target Table
- **Catalog**: `stable_classic_mj_12oq7r_catalog`
- **Schema**: `geodata`
- **Table**: `pdr_frode_synth_train_dataset`
- **Full Name**: `stable_classic_mj_12oq7r_catalog.geodata.pdr_frode_synth_train_dataset`

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Copy `.env.example` to `.env` and fill in your Databricks credentials:

```bash
cp .env.example .env
```

Edit `.env` with your Databricks connection details:
- `DATABRICKS_SERVER_HOSTNAME`: Your Databricks workspace hostname (e.g., `your-workspace.cloud.databricks.com`)
- `DATABRICKS_HTTP_PATH`: Your SQL warehouse HTTP path (e.g., `/sql/1.0/warehouses/abc123`)
- `DATABRICKS_ACCESS_TOKEN`: Your personal access token

### 3. Get Your Databricks Credentials

#### Server Hostname:
1. Go to your Databricks workspace
2. Click on your workspace name in the top right
3. Copy the hostname (without `https://`)

#### HTTP Path:
1. In Databricks, go to **SQL Warehouses** or **Compute**
2. Select your SQL warehouse
3. Click **Connection Details**
4. Copy the **HTTP Path**

#### Access Token:
1. Click your username in the top right corner
2. Go to **User Settings**
3. Click **Developer** → **Access tokens**
4. Click **Generate new token**
5. Copy and save the token securely

## Usage

### Basic Connection and Query

```bash
python connect_databricks.py
```

This will:
- Connect to Databricks
- Display the table schema
- Show the row count
- Fetch and display sample data

### Using in Your Code

```python
from connect_databricks import DatabricksConnector

# Initialize connector
connector = DatabricksConnector()

# Connect and get table info
connector.connect()
connector.get_table_info()

# Query sample data
df = connector.query_sample(limit=100)

# Execute custom queries
custom_df = connector.execute_query("""
    SELECT * 
    FROM stable_classic_mj_12oq7r_catalog.geodata.pdr_frode_synth_train_dataset 
    WHERE your_condition
""")

# Close connection
connector.close()
```

## Features

- ✅ Secure connection to Databricks using access tokens
- ✅ Automatic table schema inspection
- ✅ Row count and statistics
- ✅ Sample data querying
- ✅ Custom SQL query execution
- ✅ Pandas DataFrame integration
- ✅ Environment-based configuration

## Requirements

- Python 3.8+
- Databricks workspace access
- SQL warehouse or compute cluster
- Personal access token

## Machine Learning Model

### Fraud Detection Model

A complete ML pipeline for detecting fraud in Italian gas distribution data.

#### Training the Model

```bash
python fraud_detection_model.py
```

This will:
- Load data from Databricks
- Perform exploratory data analysis
- Engineer features (geographic, temporal, consumption-based)
- Handle class imbalance with SMOTE
- Train multiple models (Logistic Regression, Random Forest, Gradient Boosting, XGBoost)
- Evaluate and compare models
- Save the best model

**Models trained:**
- Logistic Regression (baseline)
- Random Forest
- Gradient Boosting
- XGBoost

**Features engineered:**
- Geographic features (distance from Rome, lat/lon)
- Temporal features (activation date features)
- Consumption patterns (log consumption, categories)
- Interaction features (risk × consumption)
- Encoded categorical variables

#### Making Predictions

```bash
python predict_fraud.py
```

This will:
- Load the latest trained model
- Make predictions on new data from Databricks
- Generate a CSV with predictions and probabilities
- Show high-risk cases

#### Interactive Analysis

Open the Jupyter notebook for interactive exploration:

```bash
jupyter notebook fraud_analysis.ipynb
```

The notebook includes:
- Data visualization and EDA
- Interactive model training
- ROC curves and confusion matrices
- Feature importance analysis

### Model Files

Trained models are saved in the `models/` directory with timestamps:
- `fraud_model_TIMESTAMP.joblib` - Trained model
- `scaler_TIMESTAMP.joblib` - Feature scaler
- `label_encoders_TIMESTAMP.joblib` - Categorical encoders
- `feature_names_TIMESTAMP.joblib` - Feature list
- `metadata_TIMESTAMP.joblib` - Model metadata

## Quick Start

### Option A: Use the Interactive Web App 🎨

1. **Install dependencies**: `pip install -r requirements.txt`
2. **Configure credentials**: Copy `.env.example` to `.env` and add your Databricks credentials
3. **Train model**: `python fraud_detection_model.py`
4. **Run the app**: `./run_app.sh` or `streamlit run app.py`
5. **Access**: Open browser at `http://localhost:8501`

See `QUICKSTART_APP.md` for detailed app usage guide.

### Option B: Use Python Scripts 🐍

1. **Install dependencies**: `pip install -r requirements.txt`
2. **Configure credentials**: Copy `.env.example` to `.env` and add your Databricks credentials
3. **Train model**: `python fraud_detection_model.py`
4. **Make predictions**: `python predict_fraud.py`
5. **View results**: Check `MODEL_RESULTS.md` for detailed performance metrics

## Model Performance

✅ **Best Model**: Random Forest  
✅ **Accuracy**: 100%  
✅ **F1-Score**: 1.0000  
✅ **ROC-AUC**: 1.0000  

See `MODEL_RESULTS.md` for complete analysis.

## 🎨 Databricks App (Web Interface)

We've created a complete **Streamlit web application** for interactive fraud detection!

### Features:
- 🏠 **Dashboard**: Real-time metrics, maps, and visualizations
- 📊 **Data Explorer**: Filter, search, and export data
- 🔮 **Predict Fraud**: Single and batch predictions
- 📈 **Analytics**: Trends, patterns, and insights
- ℹ️ **Model Info**: Performance metrics and documentation

### Run Locally:
```bash
streamlit run app.py
```

### Deploy to Databricks:
See `DATABRICKS_APP_DEPLOYMENT.md` for complete deployment guide.

## Project Structure

```
databricks-med-vibecoding-app/
├── app.py                          # 🎨 Streamlit web application
├── app.yaml                        # Databricks app configuration
├── run_app.sh                      # Script to run app locally
├── connect_databricks.py           # Databricks connection handler
├── fraud_detection_model.py        # ML model training pipeline
├── predict_fraud.py                # Make predictions with trained model
├── fraud_analysis.ipynb            # Interactive Jupyter notebook
├── requirements.txt                # Python dependencies
├── .env                            # Configuration (not in git)
├── .env.example                    # Configuration template
├── models/                         # Saved models directory
├── MODEL_RESULTS.md               # Detailed model performance results
├── DATABRICKS_APP_DEPLOYMENT.md   # App deployment guide
├── DATABRICKS_APP_SUMMARY.md      # Complete app overview
├── APP_FEATURES.md                # Detailed feature documentation
├── QUICKSTART_APP.md              # Quick start guide for app
└── README.md                      # This file
```

## Security Notes

- Never commit your `.env` file to version control
- Keep your access token secure
- Rotate tokens regularly
- Use workspace-level or service principal authentication for production
