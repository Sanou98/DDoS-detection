#!/usr/bin/env python3
"""
Script de test pour les modèles Deep Learning (ANN, CNN, LSTM)
"""

import sys
from pathlib import Path

# Ajouter le chemin des modèles
sys.path.append(str(Path(__file__).parent / 'ml_models'))

from ddos_classifier import DDoSClassifier

def test_models():
    """Test des 3 modèles Deep Learning"""
    print("="*60)
    print("TEST DES MODÈLES DEEP LEARNING")
    print("="*60)
    
    # Initialiser le classificateur
    classifier = DDoSClassifier(model_dir='ml_models/models')
    
    print("\n1️⃣ Vérification de l'architecture des modèles...")
    
    # Créer les modèles pour vérifier l'architecture
    try:
        ann = classifier.create_ann_model(9)  # 9 features
        print("✅ Modèle ANN créé avec succès")
        ann.summary()
        
        cnn = classifier.create_cnn_model(9)
        print("\n✅ Modèle CNN créé avec succès")
        cnn.summary()
        
        lstm = classifier.create_lstm_model(9)
        print("\n✅ Modèle LSTM créé avec succès")
        lstm.summary()
        
    except Exception as e:
        print(f"❌ Erreur lors de la création des modèles: {e}")
        return False
    
    print("\n2️⃣ Vérification du dataset...")
    
    # Vérifier si le dataset existe
    dataset_path = Path("C:/Users/Sanou/Documents/MEMOIRE_M2/données/DDoS/DDOS Dataset.csv")
    
    if dataset_path.exists():
        print(f"✅ Dataset trouvé: {dataset_path}")
        print(f"   Taille: {dataset_path.stat().st_size / (1024*1024):.2f} MB")
    else:
        print(f"⚠️ Dataset non trouvé: {dataset_path}")
        print("   Vous devrez fournir un dataset pour l'entraînement")
    
    print("\n3️⃣ Vérification des dossiers...")
    
    # Vérifier les dossiers
    model_dir = Path('ml_models/models')
    if model_dir.exists():
        print(f"✅ Dossier des modèles: {model_dir.absolute()}")
    else:
        print(f"❌ Dossier manquant: {model_dir}")
    
    incoming_dir = Path('../données/incoming')
    if incoming_dir.exists():
        print(f"✅ Dossier des données entrantes: {incoming_dir.absolute()}")
    else:
        print(f"❌ Dossier manquant: {incoming_dir}")
    
    print("\n" + "="*60)
    print("RÉSUMÉ")
    print("="*60)
    print("✅ Architecture des 3 modèles (ANN, CNN, LSTM) : OK")
    print("✅ Imports et dépendances : OK")
    print("\nProchaines étapes:")
    print("1. Entraîner les modèles avec votre dataset")
    print("2. Les modèles seront sauvegardés dans ml_models/models/")
    print("3. L'API pourra les charger automatiquement")
    
    print("\n📝 Commande pour entraîner:")
    print("   python ml_models/ddos_classifier.py --train")
    
    return True

if __name__ == "__main__":
    test_models()
