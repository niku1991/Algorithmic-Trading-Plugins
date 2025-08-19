import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.model_selection import train_test_split, cross_val_score, TimeSeriesSplit
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import xgboost as xgb
import lightgbm as lgb
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
import joblib
import logging
from typing import Dict, List, Tuple, Any
import json
from datetime import datetime

logger = logging.getLogger(__name__)

class EnsemblePredictionModel:
    def __init__(self):
        self.models = {}
        self.feature_importance = {}
        self.performance_metrics = {}
        self.is_trained = False
        
    def create_xgboost_model(self) -> xgb.XGBRegressor:
        """Create XGBoost model with optimized parameters"""
        return xgb.XGBRegressor(
            n_estimators=300,
            max_depth=8,
            learning_rate=0.1,
            subsample=0.8,
            colsample_bytree=0.8,
            random_state=42,
            n_jobs=-1,
            tree_method='hist'
        )
    
    def create_lightgbm_model(self) -> lgb.LGBMRegressor:
        """Create LightGBM model with optimized parameters"""
        return lgb.LGBMRegressor(
            n_estimators=300,
            max_depth=8,
            learning_rate=0.1,
            subsample=0.8,
            colsample_bytree=0.8,
            random_state=42,
            n_jobs=-1,
            verbose=-1
        )
    
    def create_neural_network(self, input_dim: int) -> keras.Model:
        """Create deep neural network for price prediction"""
        model = keras.Sequential([
            layers.Dense(256, activation='relu', input_shape=(input_dim,)),
            layers.BatchNormalization(),
            layers.Dropout(0.3),
            
            layers.Dense(128, activation='relu'),
            layers.BatchNormalization(),
            layers.Dropout(0.2),
            
            layers.Dense(64, activation='relu'),
            layers.BatchNormalization(),
            layers.Dropout(0.2),
            
            layers.Dense(32, activation='relu'),
            layers.Dropout(0.1),
            
            layers.Dense(1, activation='linear')
        ])
        
        model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=0.001),
            loss='mse',
            metrics=['mae']
        )
        
        return model
    
    def create_lstm_model(self, sequence_length: int, n_features: int) -> keras.Model:
        """Create LSTM model for time series prediction"""
        model = keras.Sequential([
            layers.LSTM(128, return_sequences=True, input_shape=(sequence_length, n_features)),
            layers.Dropout(0.2),
            
            layers.LSTM(64, return_sequences=True),
            layers.Dropout(0.2),
            
            layers.LSTM(32, return_sequences=False),
            layers.Dropout(0.2),
            
            layers.Dense(16, activation='relu'),
            layers.Dense(1, activation='linear')
        ])
        
        model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=0.001),
            loss='mse',
            metrics=['mae']
        )
        
        return model
    
    def prepare_lstm_data(self, X: np.ndarray, y: np.ndarray, sequence_length: int = 60) -> Tuple[np.ndarray, np.ndarray]:
        """Prepare data for LSTM model"""
        X_lstm = []
        y_lstm = []
        
        for i in range(sequence_length, len(X)):
            X_lstm.append(X[i-sequence_length:i])
            y_lstm.append(y[i])
        
        return np.array(X_lstm), np.array(y_lstm)
    
    def train_models(self, X: np.ndarray, y: np.ndarray, feature_names: List[str]) -> Dict[str, Any]:
        """Train ensemble of models"""
        try:
            logger.info("Starting model training...")
            
            # Split data with time series consideration
            split_idx = int(len(X) * 0.8)
            X_train, X_test = X[:split_idx], X[split_idx:]
            y_train, y_test = y[:split_idx], y[split_idx:]
            
            # Train XGBoost
            logger.info("Training XGBoost model...")
            xgb_model = self.create_xgboost_model()
            xgb_model.fit(X_train, y_train)
            self.models['xgboost'] = xgb_model
            
            # Train LightGBM
            logger.info("Training LightGBM model...")
            lgb_model = self.create_lightgbm_model()
            lgb_model.fit(X_train, y_train)
            self.models['lightgbm'] = lgb_model
            
            # Train Neural Network
            logger.info("Training Neural Network...")
            nn_model = self.create_neural_network(X_train.shape[1])
            early_stopping = keras.callbacks.EarlyStopping(
                monitor='val_loss', patience=10, restore_best_weights=True
            )
            
            nn_model.fit(
                X_train, y_train,
                validation_data=(X_test, y_test),
                epochs=100,
                batch_size=64,
                callbacks=[early_stopping],
                verbose=0
            )
            self.models['neural_network'] = nn_model
            
            # Train LSTM
            logger.info("Training LSTM model...")
            sequence_length = 60
            X_lstm_train, y_lstm_train = self.prepare_lstm_data(X_train, y_train, sequence_length)
            X_lstm_test, y_lstm_test = self.prepare_lstm_data(X_test, y_test, sequence_length)
            
            if len(X_lstm_train) > 0:
                lstm_model = self.create_lstm_model(sequence_length, X_train.shape[1])
                lstm_model.fit(
                    X_lstm_train, y_lstm_train,
                    validation_data=(X_lstm_test, y_lstm_test),
                    epochs=50,
                    batch_size=32,
                    callbacks=[early_stopping],
                    verbose=0
                )
                self.models['lstm'] = lstm_model
            
            # Evaluate models
            self.evaluate_models(X_test, y_test)
            
            # Extract feature importance
            self.extract_feature_importance(feature_names)
            
            self.is_trained = True
            logger.info("Model training completed successfully!")
            
            return self.performance_metrics
            
        except Exception as e:
            logger.error(f"Error training models: {e}")
            return {}
    
    def evaluate_models(self, X_test: np.ndarray, y_test: np.ndarray):
        """Evaluate model performance"""
        for model_name, model in self.models.items():
            try:
                if model_name == 'lstm':
                    # Special handling for LSTM
                    sequence_length = 60
                    X_lstm_test, y_lstm_test = self.prepare_lstm_data(X_test, y_test, sequence_length)
                    if len(X_lstm_test) > 0:
                        y_pred = model.predict(X_lstm_test, verbose=0).flatten()
                        y_true = y_lstm_test
                    else:
                        continue
                else:
                    y_pred = model.predict(X_test)
                    y_true = y_test
                
                # Calculate metrics
                mse = mean_squared_error(y_true, y_pred)
                mae = mean_absolute_error(y_true, y_pred)
                r2 = r2_score(y_true, y_pred)
                
                # Calculate directional accuracy
                direction_accuracy = np.mean(np.sign(y_pred) == np.sign(y_true))
                
                self.performance_metrics[model_name] = {
                    'mse': mse,
                    'mae': mae,
                    'r2': r2,
                    'direction_accuracy': direction_accuracy,
                    'rmse': np.sqrt(mse)
                }
                
                logger.info(f"{model_name} - MSE: {mse:.6f}, MAE: {mae:.6f}, R2: {r2:.4f}, Direction Accuracy: {direction_accuracy:.4f}")
                
            except Exception as e:
                logger.error(f"Error evaluating {model_name}: {e}")
    
    def extract_feature_importance(self, feature_names: List[str]):
        """Extract feature importance from tree-based models"""
        for model_name, model in self.models.items():
            if hasattr(model, 'feature_importances_'):
                importance_dict = dict(zip(feature_names, model.feature_importances_))
                self.feature_importance[model_name] = sorted(
                    importance_dict.items(), 
                    key=lambda x: x[1], 
                    reverse=True
                )[:20]  # Top 20 features
    
    def predict(self, X: np.ndarray, return_confidence: bool = True) -> Dict[str, Any]:
        """Make ensemble predictions"""
        if not self.is_trained:
            logger.warning("Models not trained yet!")
            return {'prediction': 0, 'confidence': 0, 'individual_predictions': {}}
        
        try:
            predictions = {}
            
            # Get predictions from each model
            for model_name, model in self.models.items():
                if model_name == 'lstm':
                    # For LSTM, we need sequence data
                    if len(X) >= 60:
                        X_lstm = X[-60:].reshape(1, 60, -1)
                        pred = model.predict(X_lstm, verbose=0)[0][0]
                        predictions[model_name] = pred
                else:
                    pred = model.predict(X.reshape(1, -1))[0]
                    predictions[model_name] = pred
            
            if not predictions:
                return {'prediction': 0, 'confidence': 0, 'individual_predictions': {}}
            
            # Ensemble prediction (weighted average based on performance)
            weights = self._calculate_model_weights()
            ensemble_pred = sum(predictions[name] * weights.get(name, 1/len(predictions)) 
                              for name in predictions) / sum(weights.values())
            
            # Calculate confidence based on agreement between models
            pred_values = list(predictions.values())
            confidence = 1 - (np.std(pred_values) / (np.mean(np.abs(pred_values)) + 1e-10))
            confidence = max(0, min(1, confidence))
            
            return {
                'prediction': ensemble_pred,
                'confidence': confidence,
                'individual_predictions': predictions,
                'signal_strength': self._calculate_signal_strength(ensemble_pred, confidence)
            }
            
        except Exception as e:
            logger.error(f"Error making prediction: {e}")
            return {'prediction': 0, 'confidence': 0, 'individual_predictions': {}}
    
    def _calculate_model_weights(self) -> Dict[str, float]:
        """Calculate weights based on model performance"""
        weights = {}
        
        for model_name, metrics in self.performance_metrics.items():
            # Weight based on direction accuracy and R2 score
            direction_acc = metrics.get('direction_accuracy', 0.5)
            r2 = max(0, metrics.get('r2', 0))
            
            weight = (direction_acc * 0.7) + (r2 * 0.3)
            weights[model_name] = weight
        
        # Normalize weights
        total_weight = sum(weights.values())
        if total_weight > 0:
            weights = {k: v/total_weight for k, v in weights.items()}
        else:
            # Equal weights if no performance data
            weights = {name: 1/len(self.models) for name in self.models.keys()}
        
        return weights
    
    def _calculate_signal_strength(self, prediction: float, confidence: float) -> str:
        """Calculate signal strength based on prediction and confidence"""
        abs_pred = abs(prediction)
        
        if confidence < 0.6:
            return 'WEAK'
        elif abs_pred > 0.005 and confidence > 0.8:
            return 'STRONG'
        elif abs_pred > 0.002 and confidence > 0.7:
            return 'MEDIUM'
        else:
            return 'WEAK'
    
    def save_models(self, filepath: str):
        """Save trained models"""
        try:
            model_data = {
                'performance_metrics': self.performance_metrics,
                'feature_importance': self.feature_importance,
                'is_trained': self.is_trained,
                'timestamp': datetime.now().isoformat()
            }
            
            # Save sklearn models
            for name, model in self.models.items():
                if name in ['xgboost', 'lightgbm']:
                    joblib.dump(model, f"{filepath}_{name}.pkl")
                elif name in ['neural_network', 'lstm']:
                    model.save(f"{filepath}_{name}.h5")
            
            # Save metadata
            with open(f"{filepath}_metadata.json", 'w') as f:
                json.dump(model_data, f, indent=2)
            
            logger.info(f"Models saved to {filepath}")
            
        except Exception as e:
            logger.error(f"Error saving models: {e}")
    
    def load_models(self, filepath: str):
        """Load trained models"""
        try:
            # Load metadata
            with open(f"{filepath}_metadata.json", 'r') as f:
                model_data = json.load(f)
            
            self.performance_metrics = model_data['performance_metrics']
            self.feature_importance = model_data['feature_importance']
            self.is_trained = model_data['is_trained']
            
            # Load models
            try:
                self.models['xgboost'] = joblib.load(f"{filepath}_xgboost.pkl")
            except:
                pass
                
            try:
                self.models['lightgbm'] = joblib.load(f"{filepath}_lightgbm.pkl")
            except:
                pass
                
            try:
                self.models['neural_network'] = keras.models.load_model(f"{filepath}_neural_network.h5")
            except:
                pass
                
            try:
                self.models['lstm'] = keras.models.load_model(f"{filepath}_lstm.h5")
            except:
                pass
            
            logger.info(f"Models loaded from {filepath}")
            
        except Exception as e:
            logger.error(f"Error loading models: {e}")
    
    def get_model_summary(self) -> Dict[str, Any]:
        """Get summary of model performance"""
        return {
            'is_trained': self.is_trained,
            'num_models': len(self.models),
            'model_names': list(self.models.keys()),
            'performance_metrics': self.performance_metrics,
            'top_features': {name: importance[:5] for name, importance in self.feature_importance.items()}
        }

class AdvancedSignalGenerator:
    def __init__(self, prediction_model: EnsemblePredictionModel):
        self.prediction_model = prediction_model
        self.signal_history = []
        
    def generate_trading_signal(self, features: np.ndarray, current_price: float) -> Dict[str, Any]:
        """Generate comprehensive trading signal"""
        try:
            # Get AI prediction
            prediction_result = self.prediction_model.predict(features)
            
            prediction = prediction_result['prediction']
            confidence = prediction_result['confidence']
            signal_strength = prediction_result['signal_strength']
            
            # Determine signal direction and strength
            if prediction > 0.002 and confidence > 0.7:  # Strong bullish
                signal = 'BUY'
                strength = 'STRONG' if confidence > 0.8 else 'MEDIUM'
            elif prediction < -0.002 and confidence > 0.7:  # Strong bearish
                signal = 'SELL'
                strength = 'STRONG' if confidence > 0.8 else 'MEDIUM'
            elif abs(prediction) > 0.001 and confidence > 0.6:  # Weak signal
                signal = 'BUY' if prediction > 0 else 'SELL'
                strength = 'WEAK'
            else:
                signal = 'HOLD'
                strength = 'NONE'
            
            # Calculate target price and stop loss
            if signal == 'BUY':
                target_price = current_price * (1 + abs(prediction))
                stop_loss = current_price * (1 - 0.02)  # 2% stop loss
            elif signal == 'SELL':
                target_price = current_price * (1 - abs(prediction))
                stop_loss = current_price * (1 + 0.02)  # 2% stop loss
            else:
                target_price = current_price
                stop_loss = current_price
            
            signal_data = {
                'timestamp': datetime.now().isoformat(),
                'signal': signal,
                'strength': strength,
                'confidence': confidence,
                'prediction': prediction,
                'current_price': current_price,
                'target_price': target_price,
                'stop_loss': stop_loss,
                'expected_return': abs(prediction),
                'risk_reward_ratio': abs(prediction) / 0.02,  # Expected return / stop loss
                'individual_predictions': prediction_result['individual_predictions']
            }
            
            # Store signal history
            self.signal_history.append(signal_data)
            if len(self.signal_history) > 1000:
                self.signal_history = self.signal_history[-1000:]
            
            return signal_data
            
        except Exception as e:
            logger.error(f"Error generating trading signal: {e}")
            return {
                'timestamp': datetime.now().isoformat(),
                'signal': 'HOLD',
                'strength': 'NONE',
                'confidence': 0,
                'prediction': 0,
                'current_price': current_price,
                'target_price': current_price,
                'stop_loss': current_price,
                'expected_return': 0,
                'risk_reward_ratio': 0,
                'individual_predictions': {}
            }
    
    def get_signal_statistics(self) -> Dict[str, Any]:
        """Get statistics about generated signals"""
        if not self.signal_history:
            return {}
        
        signals_df = pd.DataFrame(self.signal_history)
        
        return {
            'total_signals': len(self.signal_history),
            'buy_signals': len(signals_df[signals_df['signal'] == 'BUY']),
            'sell_signals': len(signals_df[signals_df['signal'] == 'SELL']),
            'hold_signals': len(signals_df[signals_df['signal'] == 'HOLD']),
            'average_confidence': signals_df['confidence'].mean(),
            'strong_signals': len(signals_df[signals_df['strength'] == 'STRONG']),
            'medium_signals': len(signals_df[signals_df['strength'] == 'MEDIUM']),
            'weak_signals': len(signals_df[signals_df['strength'] == 'WEAK'])
        }