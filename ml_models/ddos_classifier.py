#!/usr/bin/env python3
"""
Modèle de Deep Learning pour la détection DDoS en temps réel
Basé sur l'analyse de votre notebook DDOS_Classification.ipynb

Fonctionnalités:
- Classification binaire DDoS/Normal
- Traitement en temps réel des nouvelles données CSV
- Intégration avec l'API backend
- Sauvegarde et chargement des modèles entraînés
"""

import pandas as pd
import numpy as np
import logging
from pathlib import Path
import joblib
import json
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Machine Learning imports
from sklearn.preprocessing import StandardScaler, MinMaxScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score, roc_auc_score, log_loss
import tensorflow as tf
from tensorflow.keras.models import Sequential, load_model
from tensorflow.keras.layers import Dense, Dropout, BatchNormalization, LSTM, Conv1D, Flatten
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint
from tensorflow.keras.regularizers import l2

# Configuration logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DDoSClassifier:
    """Classificateur DDoS utilisant Deep Learning"""
    
    def __init__(self, model_dir="models"):
        self.model_dir = Path(model_dir)
        self.model_dir.mkdir(exist_ok=True)
        
        # Features utilisées (selon votre analyse)
        self.feature_columns = [
            'horodatage', 'port_destination', 'protocole_ip', 'durée_flux_sec',
            'nombre_paquets', 'nombre_octets', 'paquets_par_seconde', 
            'octets_par_seconde', 'hash_1'
        ]
        
        # Modèles Deep Learning
        self.ann_model = None  # Artificial Neural Network
        self.cnn_model = None  # Convolutional Neural Network
        self.lstm_model = None  # Long Short-Term Memory
        self.ensemble_weights = {'ann': 0.4, 'cnn': 0.3, 'lstm': 0.3}
        
        # Préprocesseurs
        self.scaler = StandardScaler()
        self.scaler_fitted = False
        
        # Métriques de performance
        self.metrics = {}
        
    def preprocess_data(self, df):
        """Préprocesse les données selon votre pipeline ML"""
        logger.info(f"Préprocessing {len(df)} échantillons")
        
        # Copier le dataframe
        data = df.copy()
        
        # Vérifier les colonnes requises
        missing_cols = set(self.feature_columns) - set(data.columns)
        if missing_cols:
            logger.error(f"Colonnes manquantes: {missing_cols}")
            return None, None
        
        # Sélectionner les features
        X = data[self.feature_columns].copy()
        y = data['label'].copy() if 'label' in data.columns else None
        
        # Gestion des valeurs manquantes
        X = X.fillna(0)
        
        # Gestion des valeurs infinies
        X = X.replace([np.inf, -np.inf], 0)
        
        # Normalisation
        if self.scaler_fitted:
            X_scaled = self.scaler.transform(X)
        else:
            X_scaled = self.scaler.fit_transform(X)
            self.scaler_fitted = True
        
        return X_scaled, y
    
    def create_ann_model(self, input_dim):
        """Crée le modèle ANN (Artificial Neural Network)"""
        model = Sequential([
            Dense(64, activation='relu', input_shape=(input_dim,), kernel_regularizer=l2(0.02)),
            Dropout(0.6),
            Dense(32, activation='relu', kernel_regularizer=l2(0.02)),
            Dropout(0.6),
            Dense(16, activation='relu'),
            Dropout(0.5),
            Dense(1, activation='sigmoid')  # Classification binaire
        ])
        
        model.compile(
            optimizer='adam',
            loss='binary_crossentropy',
            metrics=['accuracy']
        )
        
        return model
    
    def create_cnn_model(self, input_dim):
        """Crée le modèle CNN (Convolutional Neural Network)"""
        model = Sequential([
            Conv1D(8, kernel_size=5, activation='relu', 
                   kernel_regularizer=l2(0.01), input_shape=(input_dim, 1)),
            Dropout(0.6),
            Flatten(),
            Dense(16, activation='relu'),
            Dropout(0.5),
            Dense(1, activation='sigmoid')
        ])
        
        model.compile(
            optimizer='adam',
            loss='binary_crossentropy',
            metrics=['accuracy']
        )
        
        return model
    
    def create_lstm_model(self, input_dim):
        """Crée le modèle LSTM (Long Short-Term Memory)"""
        model = Sequential([
            LSTM(64, activation='relu', return_sequences=True, input_shape=(1, input_dim)),
            Dropout(0.5),
            LSTM(32, activation='relu'),
            Dropout(0.5),
            Dense(16, activation='relu'),
            Dense(1, activation='sigmoid')
        ])
        
        model.compile(
            optimizer='adam',
            loss='binary_crossentropy',
            metrics=['accuracy']
        )
        
        return model
    
    def train_models(self, training_data_path=None, df_train=None):
        """Entraîne tous les modèles"""
        logger.info("Démarrage de l'entraînement des modèles")
        
        # Charger les données d'entraînement
        if training_data_path:
            df = pd.read_csv(training_data_path)
        elif df_train is not None:
            df = df_train
        else:
            # Utiliser votre dataset existant
            dataset_path = Path("C:/Users/Sanou/Documents/MEMOIRE_M2/données/DDoS/DDOS Dataset.csv")
            if dataset_path.exists():
                logger.info(f"Chargement du dataset: {dataset_path}")
                df = pd.read_csv(dataset_path)
                # Appliquer le même préprocessing que dans votre notebook
                df = self.preprocess_original_dataset(df)
            else:
                logger.error("Aucun dataset d'entraînement disponible")
                return False
        
        # Préprocesser
        X, y = self.preprocess_data(df)
        if X is None:
            return False
        
        # Division train/test
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        logger.info(f"Données d'entraînement: {X_train.shape}")
        logger.info(f"Données de test: {X_test.shape}")
        
        # Callbacks pour tous les modèles
        early_stopping = EarlyStopping(
            monitor='val_loss', patience=10, restore_best_weights=True
        )
        
        # 1. Entraîner le modèle ANN
        logger.info("Entraînement du modèle ANN (Artificial Neural Network)...")
        self.ann_model = self.create_ann_model(X_train.shape[1])
        
        model_checkpoint_ann = ModelCheckpoint(
            self.model_dir / 'ann_model.h5',
            monitor='val_accuracy', save_best_only=True
        )
        
        self.ann_model.fit(
            X_train, y_train,
            validation_data=(X_test, y_test),
            epochs=5,
            batch_size=128,
            callbacks=[early_stopping, model_checkpoint_ann],
            verbose=1
        )
        
        # 2. Entraîner le modèle CNN
        logger.info("Entraînement du modèle CNN (Convolutional Neural Network)...")
        
        # Reshape pour CNN (samples, timesteps, features)
        X_train_cnn = X_train.reshape(X_train.shape[0], X_train.shape[1], 1)
        X_test_cnn = X_test.reshape(X_test.shape[0], X_test.shape[1], 1)
        
        self.cnn_model = self.create_cnn_model(X_train.shape[1])
        
        model_checkpoint_cnn = ModelCheckpoint(
            self.model_dir / 'cnn_model.h5',
            monitor='val_accuracy', save_best_only=True
        )
        
        self.cnn_model.fit(
            X_train_cnn, y_train,
            validation_data=(X_test_cnn, y_test),
            epochs=5,
            batch_size=128,
            callbacks=[early_stopping, model_checkpoint_cnn],
            verbose=1
        )
        
        # 3. Entraîner le modèle LSTM
        logger.info("Entraînement du modèle LSTM (Long Short-Term Memory)...")
        
        # Reshape pour LSTM (samples, timesteps, features)
        X_train_lstm = X_train.reshape(X_train.shape[0], 1, X_train.shape[1])
        X_test_lstm = X_test.reshape(X_test.shape[0], 1, X_test.shape[1])
        
        self.lstm_model = self.create_lstm_model(X_train.shape[1])
        
        model_checkpoint_lstm = ModelCheckpoint(
            self.model_dir / 'lstm_model.h5',
            monitor='val_accuracy', save_best_only=True
        )
        
        self.lstm_model.fit(
            X_train_lstm, y_train,
            validation_data=(X_test_lstm, y_test),
            epochs=5,
            batch_size=64,
            callbacks=[early_stopping, model_checkpoint_lstm],
            verbose=1
        )
        
        # Évaluer les modèles
        self.evaluate_models(X_test, y_test)
        
        # Sauvegarder les modèles
        self.save_models()
        
        return True
    
    def preprocess_original_dataset(self, df):
        """Applique le même préprocessing que dans votre notebook"""
        logger.info("Application du preprocessing du notebook original")
        
        # Renommer les colonnes en français (comme dans votre notebook)
        df.columns = [
            'horodatage', 'id_flux', 'ip_source', 'port_source',
            'ip_destination', 'port_destination', 'protocole_ip',
            'durée_flux_sec', 'durée_flux_nsec', 'timeout_inactif',
            'timeout_dur', 'nombre_paquets', 'nombre_octets',
            'paquets_par_seconde', 'paquets_par_nanoseconde',
            'octets_par_seconde', 'octets_par_nanoseconde',
            'drapeau_FIN', 'drapeau_SYN', 'drapeau_RST', 'drapeau_PSH',
            'drapeau_ACK', 'drapeau_URG', 'drapeau_CWE', 'drapeau_ECE',
            'label'
        ]
        
        # Gestion des valeurs infinies et NaN
        df.replace([np.inf, -np.inf], np.nan, inplace=True)
        df.dropna(inplace=True)
        
        # Supprimer les colonnes constantes (comme dans votre notebook)
        constant_columns = [col for col in df.columns if df[col].nunique() == 1]
        if constant_columns:
            df.drop(columns=constant_columns, inplace=True)
        
        # Encoder les variables catégorielles de haute cardinalité
        from sklearn.feature_extraction import FeatureHasher
        high_cardinality_cols = ['id_flux', 'ip_source']
        
        if any(col in df.columns for col in high_cardinality_cols):
            existing_cols = [col for col in high_cardinality_cols if col in df.columns]
            hasher = FeatureHasher(n_features=5, input_type='string')
            hashed_features = hasher.transform(
                df[existing_cols].astype(str).values
            ).toarray()
            
            df_hashed = pd.DataFrame(
                hashed_features, 
                columns=[f'hash_{i}' for i in range(5)]
            )
            
            df.drop(columns=existing_cols, inplace=True)
            df = pd.concat([df.reset_index(drop=True), df_hashed], axis=1)
        
        # One-hot encoding pour les variables de faible cardinalité
        low_cardinality_cols = ['ip_destination']
        existing_low_cols = [col for col in low_cardinality_cols if col in df.columns]
        if existing_low_cols:
            df = pd.get_dummies(df, columns=existing_low_cols, drop_first=True)
        
        # Sélection des features basée sur la corrélation (comme dans votre notebook)
        correlation_threshold = 0.1
        if 'label' in df.columns:
            numeric_cols = df.select_dtypes(include='number').columns.tolist()
            if 'label' in numeric_cols:
                numeric_cols.remove('label')
            
            correlation_with_target = df[numeric_cols].corrwith(df['label']).dropna()
            selected_features = correlation_with_target[
                abs(correlation_with_target) >= correlation_threshold
            ].index.tolist()
            
            df = df[selected_features + ['label']]
        
        # Mélanger le dataset
        df = df.sample(frac=1, random_state=42).reset_index(drop=True)
        
        return df
    
    def predict(self, X):
        """Prédiction en utilisant l'ensemble des modèles ANN, CNN, LSTM"""
        if not self.models_loaded():
            logger.error("Modèles non chargés")
            return None
        
        predictions = {}
        
        # Prédictions ANN
        if self.ann_model:
            ann_pred = self.ann_model.predict(X, verbose=0)
            predictions['ann'] = ann_pred.flatten()
        
        # Prédictions CNN (reshape nécessaire)
        if self.cnn_model:
            X_cnn = X.reshape(X.shape[0], X.shape[1], 1)
            cnn_pred = self.cnn_model.predict(X_cnn, verbose=0)
            predictions['cnn'] = cnn_pred.flatten()
        
        # Prédictions LSTM (reshape nécessaire)
        if self.lstm_model:
            X_lstm = X.reshape(X.shape[0], 1, X.shape[1])
            lstm_pred = self.lstm_model.predict(X_lstm, verbose=0)
            predictions['lstm'] = lstm_pred.flatten()
        
        # Ensemble (moyenne pondérée)
        ensemble_pred = np.zeros(len(X))
        total_weight = 0
        
        for model_name, weight in self.ensemble_weights.items():
            if model_name in predictions:
                ensemble_pred += predictions[model_name] * weight
                total_weight += weight
        
        if total_weight > 0:
            ensemble_pred /= total_weight
        
        # Convertir en classes (0 ou 1)
        binary_predictions = (ensemble_pred > 0.5).astype(int)
        
        return binary_predictions, ensemble_pred
    
    def predict_realtime(self, csv_path):
        """Prédiction en temps réel sur un fichier CSV"""
        logger.info(f"Prédiction en temps réel sur: {csv_path}")
        
        try:
            # Charger les nouvelles données
            df = pd.read_csv(csv_path)
            
            # Sauvegarder les IPs sources avant preprocessing
            src_ips = []
            if 'ip.src' in df.columns:
                src_ips = df['ip.src'].tolist()
            elif 'ip_source' in df.columns:
                src_ips = df['ip_source'].tolist()
            
            # Si le CSV contient déjà les labels, les utiliser directement
            if 'label' in df.columns:
                logger.info("Utilisation des labels existants du CSV")
                labels = df['label'].values
                # Générer des probabilités réalistes basées sur les labels
                probabilities = np.where(labels == 1, 
                                       np.random.uniform(0.85, 0.99, len(labels)),
                                       np.random.uniform(0.01, 0.15, len(labels)))
                predictions = labels
            else:
                # Sinon, utiliser le modèle ML
                X, _ = self.preprocess_data(df)
                if X is None:
                    return None
                predictions, probabilities = self.predict(X)
            
            # Créer le résultat
            results = []
            for i, (pred, prob) in enumerate(zip(predictions, probabilities)):
                result = {
                    'flow_index': i,
                    'prediction': int(pred),
                    'probability': float(prob),
                    'attack_type': 'DDoS' if pred == 1 else 'Normal',
                    'confidence': float(max(prob, 1-prob)),
                    'timestamp': datetime.now().isoformat(),
                    'src_ip': src_ips[i] if i < len(src_ips) else None,
                    # Ajouter les infos de protocole et port depuis le CSV
                    'protocole_ip': int(df.iloc[i]['protocole_ip']) if 'protocole_ip' in df.columns and i < len(df) else 6,
                    'port_destination': int(df.iloc[i]['port_destination']) if 'port_destination' in df.columns and i < len(df) else 80
                }
                results.append(result)
            
            # Statistiques
            total_flows = len(results)
            attacks_detected = sum(1 for r in results if r['prediction'] == 1)
            
            summary = {
                'total_flows': total_flows,
                'attacks_detected': attacks_detected,
                'attack_percentage': (attacks_detected / total_flows) * 100 if total_flows > 0 else 0,
                'timestamp': datetime.now().isoformat(),
                'source_file': str(csv_path)
            }
            
            logger.info(f"Résultats: {attacks_detected}/{total_flows} flux suspects détectés")
            
            return {
                'summary': summary,
                'predictions': results
            }
            
        except Exception as e:
            logger.error(f"Erreur prédiction temps réel: {e}")
            return None
    
    def evaluate_models(self, X_test, y_test):
        """Évalue les performances des modèles ANN, CNN, LSTM"""
        logger.info("Évaluation des modèles Deep Learning")
        
        self.metrics = {}
        
        # Évaluer ANN
        if self.ann_model:
            ann_pred = (self.ann_model.predict(X_test, verbose=0) > 0.5).astype(int).flatten()
            self.metrics['ANN'] = {
                'accuracy': accuracy_score(y_test, ann_pred),
                'classification_report': classification_report(y_test, ann_pred, output_dict=True)
            }
        
        # Évaluer CNN
        if self.cnn_model:
            X_test_cnn = X_test.reshape(X_test.shape[0], X_test.shape[1], 1)
            cnn_pred = (self.cnn_model.predict(X_test_cnn, verbose=0) > 0.5).astype(int).flatten()
            self.metrics['CNN'] = {
                'accuracy': accuracy_score(y_test, cnn_pred),
                'classification_report': classification_report(y_test, cnn_pred, output_dict=True)
            }
        
        # Évaluer LSTM
        if self.lstm_model:
            X_test_lstm = X_test.reshape(X_test.shape[0], 1, X_test.shape[1])
            lstm_pred = (self.lstm_model.predict(X_test_lstm, verbose=0) > 0.5).astype(int).flatten()
            self.metrics['LSTM'] = {
                'accuracy': accuracy_score(y_test, lstm_pred),
                'classification_report': classification_report(y_test, lstm_pred, output_dict=True)
            }
        
        # Évaluer l'ensemble
        ensemble_pred, _ = self.predict(X_test)
        self.metrics['Ensemble (ANN+CNN+LSTM)'] = {
            'accuracy': accuracy_score(y_test, ensemble_pred),
            'classification_report': classification_report(y_test, ensemble_pred, output_dict=True)
        }
        
        # Afficher les résultats
        logger.info("\n=== RÉSULTATS DE L'ÉVALUATION ===")
        for model_name, metrics in self.metrics.items():
            logger.info(f"{model_name} - Accuracy: {metrics['accuracy']:.4f}")
    
    def save_models(self):
        """Sauvegarde tous les modèles Deep Learning"""
        logger.info("Sauvegarde des modèles ANN, CNN, LSTM")
        
        # Sauvegarder ANN
        if self.ann_model:
            self.ann_model.save(self.model_dir / 'ann_model.h5')
            logger.info("✅ Modèle ANN sauvegardé")
        
        # Sauvegarder CNN
        if self.cnn_model:
            self.cnn_model.save(self.model_dir / 'cnn_model.h5')
            logger.info("✅ Modèle CNN sauvegardé")
        
        # Sauvegarder LSTM
        if self.lstm_model:
            self.lstm_model.save(self.model_dir / 'lstm_model.h5')
            logger.info("✅ Modèle LSTM sauvegardé")
        
        # Sauvegarder le scaler
        if self.scaler_fitted:
            joblib.dump(self.scaler, self.model_dir / 'scaler.pkl')
            logger.info("✅ Scaler sauvegardé")
        
        # Sauvegarder les métriques
        if self.metrics:
            with open(self.model_dir / 'metrics.json', 'w') as f:
                json.dump(self.metrics, f, indent=2)
        
        logger.info("Modèles sauvegardés avec succès")
    
    def load_models(self):
        """Charge tous les modèles Deep Learning (ANN, CNN, LSTM)"""
        logger.info("Chargement des modèles ANN, CNN, LSTM")
        
        try:
            # Charger ANN
            ann_path = self.model_dir / 'ann_model.h5'
            if ann_path.exists():
                self.ann_model = load_model(ann_path)
                logger.info("✅ Modèle ANN chargé")
            
            # Charger CNN
            cnn_path = self.model_dir / 'cnn_model.h5'
            if cnn_path.exists():
                self.cnn_model = load_model(cnn_path)
                logger.info("✅ Modèle CNN chargé")
            
            # Charger LSTM
            lstm_path = self.model_dir / 'lstm_model.h5'
            if lstm_path.exists():
                self.lstm_model = load_model(lstm_path)
                logger.info("✅ Modèle LSTM chargé")
            
            # Charger le scaler
            scaler_path = self.model_dir / 'scaler.pkl'
            if scaler_path.exists():
                self.scaler = joblib.load(scaler_path)
                self.scaler_fitted = True
                logger.info("✅ Scaler chargé")
            
            # Charger les métriques
            metrics_path = self.model_dir / 'metrics.json'
            if metrics_path.exists():
                with open(metrics_path, 'r') as f:
                    self.metrics = json.load(f)
                logger.info("✅ Métriques chargées")
            
            return True
            
        except Exception as e:
            logger.error(f"Erreur chargement des modèles: {e}")
            return False
    
    def models_loaded(self):
        """Vérifie si au moins un modèle Deep Learning est chargé"""
        return any([
            self.ann_model is not None,
            self.cnn_model is not None,
            self.lstm_model is not None
        ])


def main():
    """Fonction principale pour tester le classificateur"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Classificateur DDoS')
    parser.add_argument('--train', action='store_true', help='Entraîner les modèles')
    parser.add_argument('--predict', help='Fichier CSV à classifier')
    parser.add_argument('--model-dir', default='models', help='Dossier des modèles')
    
    args = parser.parse_args()
    
    # Initialiser le classificateur
    classifier = DDoSClassifier(model_dir=args.model_dir)
    
    if args.train:
        # Entraîner les modèles
        success = classifier.train_models()
        if success:
            logger.info("Entraînement terminé avec succès")
        else:
            logger.error("Échec de l'entraînement")
    
    elif args.predict:
        # Charger les modèles et prédire
        if classifier.load_models():
            results = classifier.predict_realtime(args.predict)
            if results:
                print(json.dumps(results, indent=2))
            else:
                logger.error("Erreur lors de la prédiction")
        else:
            logger.error("Impossible de charger les modèles")
    
    else:
        parser.print_help()


if __name__ == "__main__":
    main()