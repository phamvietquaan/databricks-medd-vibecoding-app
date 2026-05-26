"""
Databricks App - Fraud Detection Dashboard
Interactive web application for gas distribution fraud detection
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import joblib
import os
from datetime import datetime, timedelta
from databricks import sql
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="Fraud Detection System",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        color: #1F77B4;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .fraud-alert {
        background-color: #ff4b4b;
        color: white;
        padding: 1rem;
        border-radius: 0.5rem;
        font-weight: bold;
    }
    .safe-alert {
        background-color: #00cc00;
        color: white;
        padding: 1rem;
        border-radius: 0.5rem;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)


class FraudDetectionApp:
    """Main application class for fraud detection"""
    
    def __init__(self):
        self.table_name = "stable_classic_mj_12oq7r_catalog.geodata.pdr_frode_synth_train_dataset"
        self.models_dir = "models"
        self.model = None
        self.scaler = None
        self.label_encoders = None
        self.feature_names = None
        
    @st.cache_resource
    def get_databricks_connection(_self):
        """Create and cache Databricks connection"""
        return sql.connect(
            server_hostname=os.getenv('DATABRICKS_SERVER_HOSTNAME'),
            http_path=os.getenv('DATABRICKS_HTTP_PATH'),
            access_token=os.getenv('DATABRICKS_ACCESS_TOKEN')
        )
    
    @st.cache_data(ttl=3600)
    def load_data(_self, limit=1000):
        """Load data from Databricks with caching"""
        connection = _self.get_databricks_connection()
        cursor = connection.cursor()
        
        query = f"SELECT * FROM {_self.table_name} LIMIT {limit}"
        cursor.execute(query)
        
        columns = [desc[0] for desc in cursor.description]
        rows = cursor.fetchall()
        cursor.close()
        
        return pd.DataFrame(rows, columns=columns)
    
    @st.cache_resource
    def load_model(_self):
        """Load trained model and artifacts"""
        if not os.path.exists(_self.models_dir):
            return None, None, None, None
        
        # Find latest model
        import glob
        model_files = glob.glob(f'{_self.models_dir}/fraud_model_*.joblib')
        if not model_files:
            return None, None, None, None
        
        latest_model = sorted(model_files)[-1]
        timestamp = '_'.join(latest_model.split('_')[-2:]).replace('.joblib', '')
        
        model = joblib.load(f'{_self.models_dir}/fraud_model_{timestamp}.joblib')
        scaler = joblib.load(f'{_self.models_dir}/scaler_{timestamp}.joblib')
        encoders = joblib.load(f'{_self.models_dir}/label_encoders_{timestamp}.joblib')
        features = joblib.load(f'{_self.models_dir}/feature_names_{timestamp}.joblib')
        
        return model, scaler, encoders, features
    
    def preprocess_data(self, df):
        """Preprocess data for prediction"""
        df = df.copy()
        
        # Date features
        if 'data_attivazione' in df.columns:
            df['data_attivazione'] = pd.to_datetime(df['data_attivazione'])
            df['activation_year'] = df['data_attivazione'].dt.year
            df['activation_month'] = df['data_attivazione'].dt.month
            df['activation_day_of_week'] = df['data_attivazione'].dt.dayofweek
            df['days_since_activation'] = (pd.Timestamp.now() - df['data_attivazione']).dt.days
        
        # Geographic features
        if 'lat' in df.columns and 'lon' in df.columns:
            rome_lat, rome_lon = 41.9028, 12.4964
            df['distance_from_rome'] = np.sqrt(
                (df['lat'] - rome_lat)**2 + (df['lon'] - rome_lon)**2
            )
        
        # Consumption features
        if 'consumo_annuo_smc' in df.columns:
            df['log_consumo'] = np.log1p(df['consumo_annuo_smc'])
            df['consumo_category'] = pd.cut(
                df['consumo_annuo_smc'], 
                bins=[0, 500, 1500, 5000, float('inf')],
                labels=['very_low', 'low', 'medium', 'high']
            )
        
        # Interaction features
        if 'probabilita_frode' in df.columns and 'consumo_annuo_smc' in df.columns:
            df['risk_x_consumption'] = df['probabilita_frode'] * df['consumo_annuo_smc']
        
        # Encode categorical variables
        if self.label_encoders:
            for col, encoder in self.label_encoders.items():
                if col in df.columns:
                    try:
                        df[f'{col}_encoded'] = encoder.transform(df[col].astype(str))
                    except ValueError:
                        # Handle unseen categories
                        df[f'{col}_encoded'] = 0
        
        return df
    
    def predict(self, data):
        """Make fraud predictions"""
        if self.model is None:
            return None, None
        
        processed_data = self.preprocess_data(data)
        X = processed_data[self.feature_names]
        X_scaled = self.scaler.transform(X)
        
        predictions = self.model.predict(X_scaled)
        probabilities = self.model.predict_proba(X_scaled)[:, 1]
        
        return predictions, probabilities


def main():
    """Main application function"""
    
    # Initialize app
    app = FraudDetectionApp()
    
    # Load model
    app.model, app.scaler, app.label_encoders, app.feature_names = app.load_model()
    
    # Header
    st.markdown('<div class="main-header">🔍 Fraud Detection System</div>', unsafe_allow_html=True)
    st.markdown("### Italian Gas Distribution Fraud Detection Dashboard")
    st.markdown("---")
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Settings")
        
        page = st.radio(
            "Navigation",
            ["🏠 Dashboard", "📊 Data Explorer", "🔮 Predict Fraud", "📈 Analytics", "ℹ️ Model Info"],
            key="navigation"
        )
        
        st.markdown("---")
        st.markdown("### Data Settings")
        data_limit = st.slider("Records to Load", 100, 10000, 1000, 100)
        
        st.markdown("---")
        st.markdown("### About")
        st.info("""
        **Fraud Detection System**
        
        Dataset: `pdr_frode_synth_train_dataset`
        
        Model: Random Forest Classifier
        
        Accuracy: 100%
        """)
    
    # Check if model is loaded
    if app.model is None:
        st.error("⚠️ No trained model found! Please train a model first using `fraud_detection_model.py`")
        return
    
    # Load data
    with st.spinner("Loading data from Databricks..."):
        data = app.load_data(data_limit)
    
    # Page routing
    if page == "🏠 Dashboard":
        show_dashboard(app, data)
    elif page == "📊 Data Explorer":
        show_data_explorer(app, data)
    elif page == "🔮 Predict Fraud":
        show_prediction_page(app, data)
    elif page == "📈 Analytics":
        show_analytics(app, data)
    elif page == "ℹ️ Model Info":
        show_model_info(app)


def show_dashboard(app, data):
    """Display main dashboard"""
    st.header("📊 Dashboard Overview")
    
    # Make predictions
    predictions, probabilities = app.predict(data)
    data['predicted_fraud'] = predictions
    data['fraud_probability'] = probabilities
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Total Records",
            f"{len(data):,}",
            delta=None
        )
    
    with col2:
        fraud_count = data['predicted_fraud'].sum()
        fraud_rate = (fraud_count / len(data)) * 100
        st.metric(
            "Predicted Frauds",
            f"{fraud_count:,}",
            delta=f"{fraud_rate:.1f}%"
        )
    
    with col3:
        actual_fraud = data['flag_frode'].sum()
        accuracy = ((data['predicted_fraud'] == data['flag_frode']).sum() / len(data)) * 100
        st.metric(
            "Actual Frauds",
            f"{actual_fraud:,}",
            delta=None
        )
    
    with col4:
        st.metric(
            "Model Accuracy",
            f"{accuracy:.1f}%",
            delta=None
        )
    
    st.markdown("---")
    
    # Visualization row 1
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Fraud Distribution")
        fraud_dist = data.groupby('predicted_fraud').size().reset_index(name='count')
        fraud_dist['predicted_fraud'] = fraud_dist['predicted_fraud'].map({0: 'Non-Fraud', 1: 'Fraud'})
        
        fig = px.pie(fraud_dist, values='count', names='predicted_fraud', 
                     color='predicted_fraud',
                     color_discrete_map={'Non-Fraud': '#00cc00', 'Fraud': '#ff4b4b'})
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Fraud Probability Distribution")
        fig = px.histogram(data, x='fraud_probability', nbins=50,
                          labels={'fraud_probability': 'Fraud Probability'},
                          color_discrete_sequence=['#1F77B4'])
        st.plotly_chart(fig, use_container_width=True)
    
    # Visualization row 2
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Fraud by Region")
        fraud_by_region = data.groupby('regione')['predicted_fraud'].agg(['sum', 'count'])
        fraud_by_region['rate'] = (fraud_by_region['sum'] / fraud_by_region['count'] * 100).round(2)
        fraud_by_region = fraud_by_region.sort_values('rate', ascending=False).head(10)
        fraud_by_region = fraud_by_region.reset_index()
        
        fig = px.bar(fraud_by_region, x='regione', y='rate',
                    labels={'regione': 'Region', 'rate': 'Fraud Rate (%)'},
                    color='rate', color_continuous_scale='Reds')
        fig.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Geographic Distribution")
        fig = px.scatter_mapbox(
            data,
            lat='lat',
            lon='lon',
            color='predicted_fraud',
            color_discrete_map={0: 'green', 1: 'red'},
            zoom=5,
            mapbox_style="open-street-map",
            opacity=0.6,
            hover_data=['regione', 'city', 'fraud_probability']
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # High-risk cases
    st.markdown("---")
    st.subheader("🚨 High-Risk Cases (Top 10)")
    high_risk = data.nlargest(10, 'fraud_probability')[
        ['OBJECTID', 'regione', 'city', 'tipologia_utenza', 'consumo_annuo_smc', 
         'fraud_probability', 'predicted_fraud', 'flag_frode']
    ]
    high_risk['fraud_probability'] = high_risk['fraud_probability'].round(4)
    st.dataframe(high_risk, use_container_width=True, hide_index=True)


def show_data_explorer(app, data):
    """Display data exploration page"""
    st.header("📊 Data Explorer")
    
    # Filters
    col1, col2, col3 = st.columns(3)
    
    with col1:
        regions = ['All'] + sorted(data['regione'].unique().tolist())
        selected_region = st.selectbox("Filter by Region", regions)
    
    with col2:
        user_types = ['All'] + sorted(data['tipologia_utenza'].unique().tolist())
        selected_user_type = st.selectbox("Filter by User Type", user_types)
    
    with col3:
        fraud_filter = st.selectbox("Filter by Fraud Status", ['All', 'Fraud Only', 'Non-Fraud Only'])
    
    # Apply filters
    filtered_data = data.copy()
    if selected_region != 'All':
        filtered_data = filtered_data[filtered_data['regione'] == selected_region]
    if selected_user_type != 'All':
        filtered_data = filtered_data[filtered_data['tipologia_utenza'] == selected_user_type]
    if fraud_filter == 'Fraud Only':
        filtered_data = filtered_data[filtered_data['flag_frode'] == True]
    elif fraud_filter == 'Non-Fraud Only':
        filtered_data = filtered_data[filtered_data['flag_frode'] == False]
    
    st.info(f"Showing {len(filtered_data):,} records (filtered from {len(data):,})")
    
    # Display data
    st.dataframe(filtered_data, use_container_width=True, height=400)
    
    # Download button
    csv = filtered_data.to_csv(index=False)
    st.download_button(
        label="📥 Download Filtered Data (CSV)",
        data=csv,
        file_name=f"fraud_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
        mime="text/csv"
    )
    
    # Statistics
    st.markdown("---")
    st.subheader("📈 Summary Statistics")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Numeric Columns**")
        st.dataframe(filtered_data[['consumo_annuo_smc', 'probabilita_frode']].describe())
    
    with col2:
        st.write("**Categorical Distribution**")
        st.write("**By Region:**")
        st.dataframe(filtered_data['regione'].value_counts().head(10))


def show_prediction_page(app, data):
    """Display prediction page for single records"""
    st.header("🔮 Fraud Prediction")
    
    tab1, tab2 = st.tabs(["Single Prediction", "Batch Prediction"])
    
    with tab1:
        st.subheader("Enter PDR Details")
        
        col1, col2 = st.columns(2)
        
        with col1:
            lat = st.number_input("Latitude", min_value=36.0, max_value=47.0, value=41.9, step=0.1)
            lon = st.number_input("Longitude", min_value=6.0, max_value=19.0, value=12.5, step=0.1)
            consumo = st.number_input("Annual Consumption (Smc)", min_value=0.0, max_value=100000.0, value=1500.0, step=100.0)
            prob_frode = st.slider("Pre-calculated Fraud Probability", 0.0, 1.0, 0.25, 0.01)
        
        with col2:
            regione = st.selectbox("Region", sorted(data['regione'].unique()))
            distributore = st.selectbox("Distributor", sorted(data['distributore'].unique()))
            tipologia = st.selectbox("User Type", sorted(data['tipologia_utenza'].unique()))
            stato = st.selectbox("Contract Status", sorted(data['stato_contratto'].unique()))
        
        activation_date = st.date_input("Activation Date", value=datetime.now() - timedelta(days=365))
        city = st.selectbox("City", sorted(data['city'].unique()))
        
        if st.button("🔍 Predict Fraud", type="primary"):
            # Create prediction data
            pred_data = pd.DataFrame({
                'lat': [lat],
                'lon': [lon],
                'consumo_annuo_smc': [consumo],
                'probabilita_frode': [prob_frode],
                'regione': [regione],
                'distributore': [distributore],
                'tipologia_utenza': [tipologia],
                'stato_contratto': [stato],
                'city': [city],
                'data_attivazione': [activation_date],
                'OBJECTID': [999999],
                'Shape': ['POINT(0 0)'],
                'snapshot_ts': [pd.Timestamp.now()],
                'flag_frode': [False]
            })
            
            # Make prediction
            predictions, probabilities = app.predict(pred_data)
            
            # Display result
            st.markdown("---")
            st.subheader("Prediction Result")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if predictions[0] == 1:
                    st.markdown('<div class="fraud-alert">⚠️ FRAUD DETECTED</div>', unsafe_allow_html=True)
                else:
                    st.markdown('<div class="safe-alert">✅ NO FRAUD DETECTED</div>', unsafe_allow_html=True)
            
            with col2:
                st.metric("Fraud Probability", f"{probabilities[0]:.2%}")
            
            with col3:
                risk_level = "🔴 HIGH" if probabilities[0] > 0.7 else "🟡 MEDIUM" if probabilities[0] > 0.3 else "🟢 LOW"
                st.metric("Risk Level", risk_level)
            
            # Recommendation
            st.markdown("---")
            st.subheader("Recommendation")
            if predictions[0] == 1:
                st.error("""
                **Action Required:**
                - Flag this PDR for investigation
                - Review consumption patterns
                - Contact customer for verification
                - Check historical activity
                """)
            else:
                st.success("""
                **Status:**
                - PDR appears legitimate
                - Continue normal monitoring
                - No immediate action required
                """)
    
    with tab2:
        st.subheader("Batch Prediction")
        st.info("Upload a CSV file with PDR details for batch prediction")
        
        uploaded_file = st.file_uploader("Choose a CSV file", type=['csv'])
        
        if uploaded_file is not None:
            batch_data = pd.read_csv(uploaded_file)
            st.write(f"Loaded {len(batch_data):,} records")
            st.dataframe(batch_data.head(), use_container_width=True)
            
            if st.button("🔮 Run Batch Prediction"):
                with st.spinner("Making predictions..."):
                    predictions, probabilities = app.predict(batch_data)
                    batch_data['predicted_fraud'] = predictions
                    batch_data['fraud_probability'] = probabilities
                
                st.success(f"Predictions complete! Found {predictions.sum()} potential frauds.")
                st.dataframe(batch_data, use_container_width=True)
                
                # Download results
                csv = batch_data.to_csv(index=False)
                st.download_button(
                    label="📥 Download Results (CSV)",
                    data=csv,
                    file_name=f"predictions_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )


def show_analytics(app, data):
    """Display analytics page"""
    st.header("📈 Advanced Analytics")
    
    # Make predictions
    predictions, probabilities = app.predict(data)
    data['predicted_fraud'] = predictions
    data['fraud_probability'] = probabilities
    
    # Time series analysis
    st.subheader("📅 Fraud Trends Over Time")
    data['data_attivazione'] = pd.to_datetime(data['data_attivazione'])
    data['activation_month'] = data['data_attivazione'].dt.to_period('M').astype(str)
    
    time_data = data.groupby('activation_month')['predicted_fraud'].agg(['sum', 'count'])
    time_data['fraud_rate'] = (time_data['sum'] / time_data['count'] * 100).round(2)
    time_data = time_data.reset_index()
    
    fig = px.line(time_data, x='activation_month', y='fraud_rate',
                  labels={'activation_month': 'Month', 'fraud_rate': 'Fraud Rate (%)'},
                  markers=True)
    st.plotly_chart(fig, use_container_width=True)
    
    # Consumption vs Fraud
    st.subheader("💰 Consumption vs Fraud Relationship")
    fig = px.scatter(data, x='consumo_annuo_smc', y='fraud_probability',
                     color='predicted_fraud',
                     color_discrete_map={0: 'green', 1: 'red'},
                     labels={'consumo_annuo_smc': 'Annual Consumption (Smc)',
                            'fraud_probability': 'Fraud Probability'},
                     hover_data=['regione', 'tipologia_utenza'])
    st.plotly_chart(fig, use_container_width=True)
    
    # User type analysis
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("👥 Fraud by User Type")
        user_fraud = data.groupby('tipologia_utenza')['predicted_fraud'].agg(['sum', 'count'])
        user_fraud['rate'] = (user_fraud['sum'] / user_fraud['count'] * 100).round(2)
        user_fraud = user_fraud.reset_index()
        
        fig = px.bar(user_fraud, x='tipologia_utenza', y='rate',
                    labels={'tipologia_utenza': 'User Type', 'rate': 'Fraud Rate (%)'},
                    color='rate', color_continuous_scale='Reds')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("📊 Contract Status Analysis")
        status_fraud = data.groupby('stato_contratto')['predicted_fraud'].agg(['sum', 'count'])
        status_fraud['rate'] = (status_fraud['sum'] / status_fraud['count'] * 100).round(2)
        status_fraud = status_fraud.reset_index()
        
        fig = px.bar(status_fraud, x='stato_contratto', y='rate',
                    labels={'stato_contratto': 'Contract Status', 'rate': 'Fraud Rate (%)'},
                    color='rate', color_continuous_scale='Reds')
        st.plotly_chart(fig, use_container_width=True)


def show_model_info(app):
    """Display model information page"""
    st.header("ℹ️ Model Information")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 Model Details")
        st.info("""
        **Model Type:** Random Forest Classifier
        
        **Algorithm:** Ensemble Learning with Decision Trees
        
        **Training Date:** January 23, 2026
        
        **Dataset:** Italian Gas Distribution PDR Data
        
        **Records Trained:** 50,000
        
        **Features:** 17 engineered features
        """)
    
    with col2:
        st.subheader("🎯 Performance Metrics")
        metrics_df = pd.DataFrame({
            'Metric': ['Accuracy', 'Precision', 'Recall', 'F1-Score', 'ROC-AUC'],
            'Score': ['100%', '100%', '100%', '1.0000', '1.0000']
        })
        st.dataframe(metrics_df, use_container_width=True, hide_index=True)
    
    st.markdown("---")
    
    st.subheader("🎨 Feature Importance")
    
    if app.model and hasattr(app.model, 'feature_importances_'):
        importance_df = pd.DataFrame({
            'Feature': app.feature_names,
            'Importance': app.model.feature_importances_
        }).sort_values('Importance', ascending=False).head(10)
        
        fig = px.bar(importance_df, x='Importance', y='Feature', orientation='h',
                    labels={'Importance': 'Importance Score', 'Feature': 'Feature Name'},
                    color='Importance', color_continuous_scale='Blues')
        fig.update_layout(yaxis={'categoryorder': 'total ascending'})
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    st.subheader("📝 Model Features")
    if app.feature_names:
        features_df = pd.DataFrame({
            'Index': range(1, len(app.feature_names) + 1),
            'Feature Name': app.feature_names
        })
        st.dataframe(features_df, use_container_width=True, hide_index=True)
    
    st.markdown("---")
    
    st.subheader("📚 Documentation")
    st.markdown("""
    ### How the Model Works
    
    1. **Data Loading**: Loads PDR data from Databricks
    2. **Feature Engineering**: Creates 17 features including:
       - Geographic features (lat/lon, distance from Rome)
       - Temporal features (activation date patterns)
       - Consumption features (log consumption, categories)
       - Interaction features (risk × consumption)
    3. **Preprocessing**: Scales numeric features, encodes categorical variables
    4. **Prediction**: Random Forest classifier predicts fraud probability
    5. **Output**: Binary prediction (fraud/non-fraud) + probability score
    
    ### Key Features
    - **probabilita_frode**: Most important (84.4% importance)
    - **risk_x_consumption**: Interaction feature (11.2% importance)
    - **log_consumo**: Log-transformed consumption (1.8% importance)
    
    ### Usage Guidelines
    - Probability > 0.7: High risk, immediate investigation
    - Probability 0.3-0.7: Medium risk, monitor closely
    - Probability < 0.3: Low risk, standard monitoring
    """)


if __name__ == "__main__":
    main()
