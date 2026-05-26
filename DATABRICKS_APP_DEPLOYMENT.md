# Databricks App Deployment Guide

## Overview
This guide explains how to deploy the Fraud Detection App on Databricks.

## Prerequisites

1. **Databricks Workspace** with Apps feature enabled
2. **Databricks CLI** installed and configured
3. **Trained Model** (must run `fraud_detection_model.py` first)
4. **SQL Warehouse** or compute cluster running

## Deployment Methods

### Method 1: Deploy via Databricks CLI (Recommended)

#### Step 1: Install Databricks CLI
```bash
pip install databricks-cli
```

#### Step 2: Configure Authentication
```bash
databricks configure --token
```

Enter:
- Databricks Host: `https://fevm-stable-classic-mj-12oq7r.cloud.databricks.com`
- Token: Your personal access token

#### Step 3: Create Secret Scope (One-time setup)
```bash
# Create secret scope
databricks secrets create-scope fraud-detection-scope

# Add your access token to secrets
databricks secrets put-secret fraud-detection-scope databricks-token
```

#### Step 4: Deploy the App
```bash
# From your project directory
databricks apps create fraud-detection-app \
  --file app.py \
  --config app.yaml
```

#### Step 5: Start the App
```bash
databricks apps start fraud-detection-app
```

#### Step 6: Get App URL
```bash
databricks apps get fraud-detection-app
```

The app will be accessible at: `https://<workspace>/apps/fraud-detection-app`

---

### Method 2: Deploy via Databricks UI

#### Step 1: Upload Files to DBFS/Workspace

1. In Databricks workspace, go to **Workspace** → **Users** → Your folder
2. Create a new folder: `fraud-detection-app`
3. Upload these files:
   - `app.py`
   - `requirements.txt`
   - All model files from `models/` directory
   - `.env` file (or configure environment variables)

#### Step 2: Create Databricks App

1. Go to **Apps** in the left sidebar
2. Click **Create App**
3. Select **Custom App**
4. Choose **Streamlit** as framework
5. Configure:
   - **Name**: Fraud Detection System
   - **Entry Point**: `/Workspace/Users/<your-user>/fraud-detection-app/app.py`
   - **Compute**: Select or create a cluster

#### Step 3: Configure Environment Variables

In the App settings:
- `DATABRICKS_SERVER_HOSTNAME`: `fevm-stable-classic-mj-12oq7r.cloud.databricks.com`
- `DATABRICKS_HTTP_PATH`: `/sql/1.0/warehouses/14a4b5415fb7ea40`
- `DATABRICKS_ACCESS_TOKEN`: (Use secrets manager)

#### Step 4: Install Dependencies

Create a cluster init script or notebook cell:
```bash
%pip install -r requirements.txt
```

#### Step 5: Start the App

Click **Start** in the Apps interface.

---

### Method 3: Deploy via Databricks Repos (Git Integration)

#### Step 1: Connect Git Repository

1. In Databricks, go to **Repos**
2. Click **Add Repo**
3. Enter your Git repository URL
4. Clone the repository

#### Step 2: Create App from Repo

1. Go to **Apps** → **Create App**
2. Select **From Repo**
3. Choose your repository
4. Select `app.py` as entry point

#### Step 3: Configure and Start

Follow the configuration steps from Method 2.

---

## Testing Locally Before Deployment

### Run Locally

```bash
# Install Streamlit if not already installed
pip install streamlit plotly

# Run the app
streamlit run app.py
```

The app will be available at: `http://localhost:8501`

### Local Testing Checklist

- ✅ Model files exist in `models/` directory
- ✅ `.env` file is configured with credentials
- ✅ Can connect to Databricks
- ✅ Can load data from table
- ✅ Can make predictions
- ✅ All visualizations render correctly

---

## App Configuration

### Environment Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `DATABRICKS_SERVER_HOSTNAME` | Workspace hostname | `fevm-stable-classic-mj-12oq7r.cloud.databricks.com` |
| `DATABRICKS_HTTP_PATH` | SQL warehouse path | `/sql/1.0/warehouses/14a4b5415fb7ea40` |
| `DATABRICKS_ACCESS_TOKEN` | Access token | `dapi...` (use secrets) |

### Resource Configuration

Edit `app.yaml` to adjust resources:

```yaml
resources:
  cpu: "2"          # CPU cores
  memory: "4Gi"     # Memory allocation
```

For larger datasets, increase to:
```yaml
resources:
  cpu: "4"
  memory: "8Gi"
```

---

## App Features

### 🏠 Dashboard
- Key metrics overview
- Fraud distribution visualizations
- Geographic fraud mapping
- High-risk cases table

### 📊 Data Explorer
- Interactive data filtering
- Regional and user type filters
- Data export functionality
- Summary statistics

### 🔮 Predict Fraud
- **Single Prediction**: Manual input form
- **Batch Prediction**: CSV file upload
- Risk level assessment
- Action recommendations

### 📈 Analytics
- Time series fraud trends
- Consumption vs fraud analysis
- User type breakdown
- Contract status analysis

### ℹ️ Model Info
- Model performance metrics
- Feature importance visualization
- Feature list
- Documentation

---

## Monitoring and Maintenance

### Check App Status
```bash
databricks apps status fraud-detection-app
```

### View Logs
```bash
databricks apps logs fraud-detection-app
```

### Update App
```bash
# After code changes
databricks apps update fraud-detection-app \
  --file app.py \
  --config app.yaml

# Restart app
databricks apps restart fraud-detection-app
```

### Stop App
```bash
databricks apps stop fraud-detection-app
```

### Delete App
```bash
databricks apps delete fraud-detection-app
```

---

## Troubleshooting

### Issue: App won't start

**Solution:**
1. Check logs: `databricks apps logs fraud-detection-app`
2. Verify all dependencies in `requirements.txt`
3. Ensure model files are accessible
4. Check environment variables

### Issue: Can't connect to Databricks

**Solution:**
1. Verify `DATABRICKS_SERVER_HOSTNAME` is correct
2. Check access token is valid
3. Ensure SQL warehouse is running
4. Test connection with `connect_databricks.py`

### Issue: Model not found

**Solution:**
1. Ensure model files are in `models/` directory
2. Check file permissions
3. Re-train model if necessary: `python fraud_detection_model.py`

### Issue: Out of memory errors

**Solution:**
1. Reduce `data_limit` in app settings
2. Increase memory in `app.yaml`
3. Use a larger compute cluster

### Issue: Slow performance

**Solution:**
1. Enable caching decorators in code
2. Reduce data loading limits
3. Use a more powerful SQL warehouse
4. Consider data aggregation

---

## Security Best Practices

1. **Never commit tokens**: Use secrets manager
2. **Limit access**: Configure app permissions
3. **Use service principals**: For production deployments
4. **Enable audit logs**: Track app usage
5. **Regular token rotation**: Change tokens periodically

---

## Production Deployment Checklist

- [ ] Model trained on full dataset (1M records)
- [ ] Secrets configured in Databricks
- [ ] Environment variables set correctly
- [ ] Adequate compute resources allocated
- [ ] App tested locally
- [ ] Monitoring and alerts configured
- [ ] User access permissions set
- [ ] Documentation updated
- [ ] Backup strategy in place
- [ ] Disaster recovery plan documented

---

## Cost Optimization

1. **Auto-stop idle apps**: Configure timeout settings
2. **Right-size compute**: Don't over-provision resources
3. **Cache data**: Use `@st.cache_data` decorators
4. **Limit data loads**: Default to smaller datasets
5. **Schedule off-hours**: Stop app when not in use

---

## Support

For issues or questions:
1. Check Databricks documentation: https://docs.databricks.com/apps/
2. Review app logs for error messages
3. Test components individually
4. Consult `MODEL_RESULTS.md` for model details

---

## App URL

Once deployed, access your app at:
```
https://fevm-stable-classic-mj-12oq7r.cloud.databricks.com/apps/fraud-detection-app
```

---

## Next Steps

1. Deploy app to Databricks
2. Share app URL with stakeholders
3. Set up monitoring dashboard
4. Schedule model retraining
5. Collect user feedback
6. Plan feature enhancements
