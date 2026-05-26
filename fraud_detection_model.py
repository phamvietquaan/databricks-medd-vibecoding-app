"""
Fraud Detection Machine Learning Model
Dataset: stable_classic_mj_12oq7r_catalog.geodata.pdr_frode_synth_train_dataset

This script implements a complete ML pipeline for fraud detection in Italian gas distribution data.
"""

import os
import numpy as np
import pandas as pd
from datetime import datetime
import joblib

from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import (
    classification_report, confusion_matrix, roc_auc_score, 
    roc_curve, precision_recall_curve, f1_score, accuracy_score
)
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression

# Optional imports
try:
    from xgboost import XGBClassifier
    XGBOOST_AVAILABLE = True
except ImportError:
    XGBOOST_AVAILABLE = False
    print("⚠️  XGBoost not available - will train without it")

try:
    from imblearn.over_sampling import SMOTE
    SMOTE_AVAILABLE = True
except ImportError:
    SMOTE_AVAILABLE = False
    print("⚠️  imbalanced-learn not available - will train without SMOTE")

try:
    import matplotlib.pyplot as plt
    import seaborn as sns
    PLOTTING_AVAILABLE = True
except ImportError:
    PLOTTING_AVAILABLE = False
    print("⚠️  matplotlib/seaborn not available - visualization disabled")

from connect_databricks import DatabricksConnector


class FraudDetectionModel:
    """Complete ML pipeline for fraud detection"""
    
    def __init__(self, connector=None):
        self.connector = connector if connector else DatabricksConnector()
        self.data = None
        self.X_train = None
        self.X_test = None
        self.y_train = None
        self.y_test = None
        self.models = {}
        self.best_model = None
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.feature_names = []
        
    def load_data(self, limit=None):
        """Load data from Databricks table"""
        print("=" * 80)
        print("STEP 1: Loading Data from Databricks")
        print("=" * 80)
        
        spark = self.connector.connect()
        
        query = f"SELECT * FROM {self.connector.full_table_name}"
        if limit:
            query += f" LIMIT {limit}"
        
        print(f"\n🔍 Executing query...")
        
        # Use spark.sql() from connector
        df_spark = spark.sql(query)
        self.data = df_spark.toPandas()
        
        print(f"✓ Loaded {len(self.data):,} records")
        print(f"✓ Features: {len(self.data.columns)} columns")
        print(f"\nDataset shape: {self.data.shape}")
        print(f"\nTarget distribution:")
        print(self.data['flag_frode'].value_counts())
        print(f"\nFraud rate: {self.data['flag_frode'].mean():.2%}")
        
        return self.data
    
    def explore_data(self):
        """Perform exploratory data analysis"""
        print("\n" + "=" * 80)
        print("STEP 2: Exploratory Data Analysis")
        print("=" * 80)
        
        print("\n📊 Dataset Info:")
        print(self.data.info())
        
        print("\n📈 Statistical Summary:")
        print(self.data.describe())
        
        print("\n🔍 Missing Values:")
        missing = self.data.isnull().sum()
        if missing.sum() > 0:
            print(missing[missing > 0])
        else:
            print("No missing values found ✓")
        
        # Fraud distribution by region
        print("\n🌍 Fraud Distribution by Region:")
        fraud_by_region = self.data.groupby('regione')['flag_frode'].agg(['sum', 'count', 'mean'])
        fraud_by_region.columns = ['Fraud_Count', 'Total_Count', 'Fraud_Rate']
        fraud_by_region = fraud_by_region.sort_values('Fraud_Rate', ascending=False)
        print(fraud_by_region.head(10))
        
        # Fraud by user type
        print("\n👥 Fraud Distribution by User Type:")
        fraud_by_type = self.data.groupby('tipologia_utenza')['flag_frode'].agg(['sum', 'count', 'mean'])
        fraud_by_type.columns = ['Fraud_Count', 'Total_Count', 'Fraud_Rate']
        print(fraud_by_type.sort_values('Fraud_Rate', ascending=False))
        
        return self.data
    
    def feature_engineering(self):
        """Engineer features for model training"""
        print("\n" + "=" * 80)
        print("STEP 3: Feature Engineering")
        print("=" * 80)
        
        df = self.data.copy()
        
        # Convert date columns to datetime
        if 'data_attivazione' in df.columns:
            df['data_attivazione'] = pd.to_datetime(df['data_attivazione'])
            df['activation_year'] = df['data_attivazione'].dt.year
            df['activation_month'] = df['data_attivazione'].dt.month
            df['activation_day_of_week'] = df['data_attivazione'].dt.dayofweek
            df['days_since_activation'] = (pd.Timestamp.now() - df['data_attivazione']).dt.days
            print("✓ Created date-based features")
        
        # Geographic features
        if 'lat' in df.columns and 'lon' in df.columns:
            # Distance from major cities (example: Rome)
            rome_lat, rome_lon = 41.9028, 12.4964
            df['distance_from_rome'] = np.sqrt(
                (df['lat'] - rome_lat)**2 + (df['lon'] - rome_lon)**2
            )
            print("✓ Created geographic features")
        
        # Consumption-based features
        if 'consumo_annuo_smc' in df.columns:
            df['log_consumo'] = np.log1p(df['consumo_annuo_smc'])
            df['consumo_category'] = pd.cut(
                df['consumo_annuo_smc'], 
                bins=[0, 500, 1500, 5000, float('inf')],
                labels=['very_low', 'low', 'medium', 'high']
            )
            print("✓ Created consumption-based features")
        
        # Interaction features
        if 'probabilita_frode' in df.columns and 'consumo_annuo_smc' in df.columns:
            df['risk_x_consumption'] = df['probabilita_frode'] * df['consumo_annuo_smc']
            print("✓ Created interaction features")
        
        # Select features for modeling
        feature_cols = [
            'lat', 'lon', 'consumo_annuo_smc', 'probabilita_frode',
            'activation_year', 'activation_month', 'activation_day_of_week',
            'days_since_activation', 'distance_from_rome', 'log_consumo',
            'risk_x_consumption'
        ]
        
        # Encode categorical variables
        categorical_cols = ['regione', 'distributore', 'tipologia_utenza', 
                           'stato_contratto', 'city', 'consumo_category']
        
        for col in categorical_cols:
            if col in df.columns:
                le = LabelEncoder()
                df[f'{col}_encoded'] = le.fit_transform(df[col].astype(str))
                self.label_encoders[col] = le
                feature_cols.append(f'{col}_encoded')
                print(f"✓ Encoded: {col} ({len(le.classes_)} categories)")
        
        # Prepare final feature set
        available_features = [f for f in feature_cols if f in df.columns]
        self.feature_names = available_features
        
        X = df[available_features]
        y = df['flag_frode'].astype(int)
        
        print(f"\n✓ Final feature set: {len(available_features)} features")
        print(f"✓ Features: {available_features}")
        
        return X, y
    
    def prepare_train_test_split(self, X, y, test_size=0.2, use_smote=True):
        """Split data and handle class imbalance"""
        print("\n" + "=" * 80)
        print("STEP 4: Train-Test Split & Class Balancing")
        print("=" * 80)
        
        # Split the data
        self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
            X, y, test_size=test_size, random_state=42, stratify=y
        )
        
        print(f"\n📊 Train set: {len(self.X_train):,} samples")
        print(f"📊 Test set: {len(self.X_test):,} samples")
        print(f"\nTrain fraud rate: {self.y_train.mean():.2%}")
        print(f"Test fraud rate: {self.y_test.mean():.2%}")
        
        # Scale features
        self.X_train = pd.DataFrame(
            self.scaler.fit_transform(self.X_train),
            columns=self.feature_names
        )
        self.X_test = pd.DataFrame(
            self.scaler.transform(self.X_test),
            columns=self.feature_names
        )
        print("\n✓ Features scaled using StandardScaler")
        
        # Handle class imbalance with SMOTE
        if use_smote and SMOTE_AVAILABLE:
            smote = SMOTE(random_state=42)
            self.X_train, self.y_train = smote.fit_resample(self.X_train, self.y_train)
            print(f"✓ Applied SMOTE - New train set: {len(self.X_train):,} samples")
            print(f"✓ Balanced fraud rate: {self.y_train.mean():.2%}")
        elif use_smote and not SMOTE_AVAILABLE:
            print("⚠️  SMOTE requested but not available - using class weights instead")
        
        return self.X_train, self.X_test, self.y_train, self.y_test
    
    def train_models(self):
        """Train multiple ML models"""
        print("\n" + "=" * 80)
        print("STEP 5: Model Training")
        print("=" * 80)
        
        # Define models
        models_config = {
            'Logistic Regression': LogisticRegression(
                max_iter=1000, 
                random_state=42,
                class_weight='balanced'
            ),
            'Random Forest': RandomForestClassifier(
                n_estimators=100,
                max_depth=10,
                random_state=42,
                n_jobs=-1,
                class_weight='balanced'
            ),
            'Gradient Boosting': GradientBoostingClassifier(
                n_estimators=100,
                learning_rate=0.1,
                max_depth=5,
                random_state=42
            )
        }
        
        # Add XGBoost if available
        if XGBOOST_AVAILABLE:
            models_config['XGBoost'] = XGBClassifier(
                n_estimators=100,
                learning_rate=0.1,
                max_depth=5,
                random_state=42,
                eval_metric='logloss'
            )
        
        results = []
        
        for name, model in models_config.items():
            print(f"\n🔄 Training {name}...")
            
            # Train model
            model.fit(self.X_train, self.y_train)
            
            # Predictions
            y_pred = model.predict(self.X_test)
            y_pred_proba = model.predict_proba(self.X_test)[:, 1]
            
            # Metrics
            accuracy = accuracy_score(self.y_test, y_pred)
            f1 = f1_score(self.y_test, y_pred)
            roc_auc = roc_auc_score(self.y_test, y_pred_proba)
            
            # Cross-validation
            cv_scores = cross_val_score(model, self.X_train, self.y_train, cv=5, scoring='f1')
            
            results.append({
                'Model': name,
                'Accuracy': accuracy,
                'F1-Score': f1,
                'ROC-AUC': roc_auc,
                'CV F1-Score': cv_scores.mean(),
                'CV Std': cv_scores.std()
            })
            
            self.models[name] = {
                'model': model,
                'predictions': y_pred,
                'probabilities': y_pred_proba,
                'metrics': {
                    'accuracy': accuracy,
                    'f1': f1,
                    'roc_auc': roc_auc
                }
            }
            
            print(f"  ✓ Accuracy: {accuracy:.4f}")
            print(f"  ✓ F1-Score: {f1:.4f}")
            print(f"  ✓ ROC-AUC: {roc_auc:.4f}")
            print(f"  ✓ CV F1-Score: {cv_scores.mean():.4f} (+/- {cv_scores.std():.4f})")
        
        # Create results dataframe
        results_df = pd.DataFrame(results)
        results_df = results_df.sort_values('F1-Score', ascending=False)
        
        print("\n" + "=" * 80)
        print("📊 MODEL COMPARISON")
        print("=" * 80)
        print(results_df.to_string(index=False))
        
        # Select best model
        best_model_name = results_df.iloc[0]['Model']
        self.best_model = self.models[best_model_name]['model']
        
        print(f"\n🏆 Best Model: {best_model_name}")
        print(f"   F1-Score: {results_df.iloc[0]['F1-Score']:.4f}")
        
        return results_df
    
    def evaluate_best_model(self):
        """Detailed evaluation of the best model"""
        print("\n" + "=" * 80)
        print("STEP 6: Best Model Evaluation")
        print("=" * 80)
        
        best_model_name = None
        best_f1 = 0
        
        for name, model_info in self.models.items():
            if model_info['metrics']['f1'] > best_f1:
                best_f1 = model_info['metrics']['f1']
                best_model_name = name
        
        y_pred = self.models[best_model_name]['predictions']
        y_pred_proba = self.models[best_model_name]['probabilities']
        
        print(f"\n🔍 Detailed Metrics for: {best_model_name}\n")
        print(classification_report(self.y_test, y_pred, 
                                   target_names=['Non-Fraud', 'Fraud']))
        
        # Confusion Matrix
        cm = confusion_matrix(self.y_test, y_pred)
        print("\n📊 Confusion Matrix:")
        print(f"                  Predicted")
        print(f"                  Non-Fraud  Fraud")
        print(f"Actual Non-Fraud  {cm[0][0]:8d}  {cm[0][1]:5d}")
        print(f"       Fraud      {cm[1][0]:8d}  {cm[1][1]:5d}")
        
        # Feature Importance (if available)
        if hasattr(self.best_model, 'feature_importances_'):
            print("\n🎯 Top 10 Most Important Features:")
            importance_df = pd.DataFrame({
                'Feature': self.feature_names,
                'Importance': self.best_model.feature_importances_
            }).sort_values('Importance', ascending=False).head(10)
            print(importance_df.to_string(index=False))
        
        return y_pred, y_pred_proba
    
    def save_model(self, directory='models'):
        """Save the trained model and artifacts"""
        print("\n" + "=" * 80)
        print("STEP 7: Saving Model")
        print("=" * 80)
        
        os.makedirs(directory, exist_ok=True)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # Save model
        model_path = f"{directory}/fraud_model_{timestamp}.joblib"
        joblib.dump(self.best_model, model_path)
        print(f"✓ Model saved: {model_path}")
        
        # Save scaler
        scaler_path = f"{directory}/scaler_{timestamp}.joblib"
        joblib.dump(self.scaler, scaler_path)
        print(f"✓ Scaler saved: {scaler_path}")
        
        # Save label encoders
        encoders_path = f"{directory}/label_encoders_{timestamp}.joblib"
        joblib.dump(self.label_encoders, encoders_path)
        print(f"✓ Label encoders saved: {encoders_path}")
        
        # Save feature names
        features_path = f"{directory}/feature_names_{timestamp}.joblib"
        joblib.dump(self.feature_names, features_path)
        print(f"✓ Feature names saved: {features_path}")
        
        # Save metadata
        metadata = {
            'timestamp': timestamp,
            'model_type': type(self.best_model).__name__,
            'features': self.feature_names,
            'train_samples': len(self.X_train),
            'test_samples': len(self.X_test),
        }
        
        metadata_path = f"{directory}/metadata_{timestamp}.joblib"
        joblib.dump(metadata, metadata_path)
        print(f"✓ Metadata saved: {metadata_path}")
        
        return model_path
    
    def predict(self, new_data):
        """Make predictions on new data"""
        if self.best_model is None:
            raise ValueError("No trained model available. Train a model first.")
        
        # Preprocess new data
        X_new = pd.DataFrame(
            self.scaler.transform(new_data[self.feature_names]),
            columns=self.feature_names
        )
        
        predictions = self.best_model.predict(X_new)
        probabilities = self.best_model.predict_proba(X_new)[:, 1]
        
        return predictions, probabilities


def main():
    """Main execution pipeline"""
    print("\n")
    print("╔" + "=" * 78 + "╗")
    print("║" + " " * 20 + "FRAUD DETECTION ML MODEL" + " " * 34 + "║")
    print("║" + " " * 15 + "Italian Gas Distribution Fraud Detection" + " " * 22 + "║")
    print("╚" + "=" * 78 + "╝")
    
    # Initialize model
    fraud_model = FraudDetectionModel()
    
    try:
        # Step 1: Load data (use limit for faster testing, remove for full dataset)
        data = fraud_model.load_data(limit=50000)  # Remove limit=50000 for full dataset
        
        # Step 2: Explore data
        fraud_model.explore_data()
        
        # Step 3: Feature engineering
        X, y = fraud_model.feature_engineering()
        
        # Step 4: Train-test split
        fraud_model.prepare_train_test_split(X, y, use_smote=True)
        
        # Step 5: Train models
        results = fraud_model.train_models()
        
        # Step 6: Evaluate best model
        fraud_model.evaluate_best_model()
        
        # Step 7: Save model
        model_path = fraud_model.save_model()
        
        print("\n" + "=" * 80)
        print("✅ TRAINING COMPLETE!")
        print("=" * 80)
        print(f"📦 Model saved at: {model_path}")
        print("\nYou can now use this model to predict fraud on new data!")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # No need to close connection when using Spark
        fraud_model.connector.close()


if __name__ == "__main__":
    main()
