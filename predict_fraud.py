"""
Fraud Prediction Script - Load trained model and make predictions
"""

import joblib
import pandas as pd
import numpy as np
from connect_databricks import DatabricksConnector
import sklearn

# Check scikit-learn version
print(f"Current scikit-learn version: {sklearn.__version__}")


class FraudPredictor:
    """Load and use trained fraud detection model"""
    
    def __init__(self, model_path, scaler_path, encoders_path, features_path):
        """Initialize predictor with saved model artifacts"""
        try:
            self.model = joblib.load(model_path)
        except ValueError as e:
            if "missing_go_to_left" in str(e):
                print("\n❌ ERROR: scikit-learn version mismatch!")
                print(f"Current version: {sklearn.__version__}")
                print("\nThe model was trained with scikit-learn >= 1.3.0")
                print("Please upgrade scikit-learn:")
                print("  %pip install --upgrade scikit-learn>=1.3.0")
                print("\nThen restart the Python kernel:")
                print("  dbutils.library.restartPython()")
                raise RuntimeError("scikit-learn version incompatible. Please upgrade.") from e
            else:
                raise
        
        self.scaler = joblib.load(scaler_path)
        self.label_encoders = joblib.load(encoders_path)
        self.feature_names = joblib.load(features_path)
        
        print("✓ Model loaded successfully")
        print(f"✓ Features: {len(self.feature_names)}")
    
    def preprocess_data(self, df):
        """Preprocess data for prediction"""
        # Feature engineering (same as training)
        if 'data_attivazione' in df.columns:
            df['data_attivazione'] = pd.to_datetime(df['data_attivazione'])
            df['activation_year'] = df['data_attivazione'].dt.year
            df['activation_month'] = df['data_attivazione'].dt.month
            df['activation_day_of_week'] = df['data_attivazione'].dt.dayofweek
            df['days_since_activation'] = (pd.Timestamp.now() - df['data_attivazione']).dt.days
        
        if 'lat' in df.columns and 'lon' in df.columns:
            rome_lat, rome_lon = 41.9028, 12.4964
            df['distance_from_rome'] = np.sqrt(
                (df['lat'] - rome_lat)**2 + (df['lon'] - rome_lon)**2
            )
        
        if 'consumo_annuo_smc' in df.columns:
            df['log_consumo'] = np.log1p(df['consumo_annuo_smc'])
            df['consumo_category'] = pd.cut(
                df['consumo_annuo_smc'], 
                bins=[0, 500, 1500, 5000, float('inf')],
                labels=['very_low', 'low', 'medium', 'high']
            )
        
        if 'probabilita_frode' in df.columns and 'consumo_annuo_smc' in df.columns:
            df['risk_x_consumption'] = df['probabilita_frode'] * df['consumo_annuo_smc']
        
        # Encode categorical variables
        for col, encoder in self.label_encoders.items():
            if col in df.columns:
                df[f'{col}_encoded'] = encoder.transform(df[col].astype(str))
        
        return df
    
    def predict(self, data):
        """Make fraud predictions"""
        # Preprocess
        processed_data = self.preprocess_data(data.copy())
        
        # Select features
        X = processed_data[self.feature_names]
        
        # Scale
        X_scaled = self.scaler.transform(X)
        
        # Predict
        predictions = self.model.predict(X_scaled)
        probabilities = self.model.predict_proba(X_scaled)[:, 1]
        
        return predictions, probabilities
    
    def predict_from_databricks(self, limit=100):
        """Load data from Databricks and make predictions"""
        print("Loading data from Databricks...")
        connector = DatabricksConnector()
        connector.connect()
        
        query = f"SELECT * FROM {connector.full_table_name} LIMIT {limit}"
        
        # Use spark.sql() instead of cursor
        df_spark = spark.sql(query)
        data = df_spark.toPandas()
        
        connector.close()
        
        print(f"✓ Loaded {len(data)} records")
        
        # Make predictions
        predictions, probabilities = self.predict(data)
        
        # Add predictions to dataframe
        data['predicted_fraud'] = predictions
        data['fraud_probability'] = probabilities
        data['prediction_status'] = data.apply(
            lambda x: 'TRUE_POSITIVE' if x['flag_frode'] and x['predicted_fraud']
            else 'FALSE_POSITIVE' if not x['flag_frode'] and x['predicted_fraud']
            else 'FALSE_NEGATIVE' if x['flag_frode'] and not x['predicted_fraud']
            else 'TRUE_NEGATIVE', axis=1
        )
        
        return data


def main():
    """Example usage"""
    import glob
    import os
    
    print("=" * 80)
    print("Fraud Prediction Tool")
    print("=" * 80)
    
    # Find latest model files
    models_dir = 'models'
    if not os.path.exists(models_dir):
        print(f"❌ Models directory '{models_dir}' not found.")
        print("Please train a model first using fraud_detection_model.py")
        return
    
    # Get latest model files
    model_files = glob.glob(f'{models_dir}/fraud_model_*.joblib')
    if not model_files:
        print("❌ No trained models found.")
        print("Please train a model first using fraud_detection_model.py")
        return
    
    latest_model = sorted(model_files)[-1]
    # Extract timestamp from path like 'models/fraud_model_20260123_120341.joblib'
    timestamp = '_'.join(latest_model.split('_')[-2:]).replace('.joblib', '')
    
    model_path = f'{models_dir}/fraud_model_{timestamp}.joblib'
    scaler_path = f'{models_dir}/scaler_{timestamp}.joblib'
    encoders_path = f'{models_dir}/label_encoders_{timestamp}.joblib'
    features_path = f'{models_dir}/feature_names_{timestamp}.joblib'
    
    print(f"\n📦 Loading model from: {timestamp}")
    
    # Initialize predictor
    predictor = FraudPredictor(model_path, scaler_path, encoders_path, features_path)
    
    # Make predictions
    print("\n🔍 Making predictions on sample data...")
    results = predictor.predict_from_databricks(limit=100)
    
    print("\n📊 Prediction Results:")
    print(f"Total predictions: {len(results)}")
    print(f"\nPrediction breakdown:")
    print(results['prediction_status'].value_counts())
    
    print("\n🎯 High-risk cases (fraud probability > 0.7):")
    high_risk = results[results['fraud_probability'] > 0.7][
        ['OBJECTID', 'regione', 'tipologia_utenza', 'consumo_annuo_smc', 
         'fraud_probability', 'flag_frode', 'predicted_fraud']
    ].head(10)
    print(high_risk)
    
    # Save results
    output_file = 'fraud_predictions.csv'
    results.to_csv(output_file, index=False)
    print(f"\n✓ Full results saved to: {output_file}")


if __name__ == "__main__":
    main()
