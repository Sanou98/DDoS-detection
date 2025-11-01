#!/usr/bin/env python3
"""
Script de test pour simuler l'arrivée de données CSV depuis Debian
"""

import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
import time

def create_test_csv():
    """Crée un fichier CSV de test simulant du trafic réseau"""
    
    # Features attendues par le modèle
    features = [
        'horodatage', 
        'port_destination', 
        'protocole_ip', 
        'durée_flux_sec',
        'nombre_paquets', 
        'nombre_octets', 
        'paquets_par_seconde', 
        'octets_par_seconde', 
        'hash_1',
        'label'
    ]
    
    print("🔧 Génération de données de test...")
    
    # Générer 100 lignes de données de test
    n_samples = 100
    
    data = {
        'horodatage': np.random.randint(1600000000, 1700000000, n_samples),
        'port_destination': np.random.choice([80, 443, 22, 53, 21], n_samples),
        'protocole_ip': np.random.choice([6, 17, 1], n_samples),  # TCP, UDP, ICMP
        'durée_flux_sec': np.random.uniform(0.1, 10.0, n_samples),
        'nombre_paquets': np.random.randint(1, 1000, n_samples),
        'nombre_octets': np.random.randint(64, 65535, n_samples),
        'paquets_par_seconde': np.random.uniform(1, 100, n_samples),
        'octets_par_seconde': np.random.uniform(100, 10000, n_samples),
        'hash_1': np.random.uniform(-1, 1, n_samples),
        'label': np.random.choice([0, 1], n_samples, p=[0.7, 0.3])  # 30% attaques
    }
    
    df = pd.DataFrame(data)
    
    # Créer le dossier incoming s'il n'existe pas
    incoming_dir = Path('../données/incoming')
    incoming_dir.mkdir(exist_ok=True, parents=True)
    
    # Nom du fichier avec timestamp
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    csv_file = incoming_dir / f'test_capture_{timestamp}.csv'
    
    # Sauvegarder
    df.to_csv(csv_file, index=False)
    
    print(f"✅ Fichier créé: {csv_file}")
    print(f"📊 {n_samples} lignes de données")
    print(f"🎯 {sum(data['label'])} attaques simulées ({sum(data['label'])/n_samples*100:.1f}%)")
    
    return csv_file

def test_api_response():
    """Teste si l'API répond"""
    import requests
    
    print("\n🔍 Test de l'API...")
    
    try:
        # Test health endpoint
        response = requests.get('http://localhost:5000/api/health', timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ API Status: {data['status']}")
            print(f"✅ Classifier loaded: {data['classifier_loaded']}")
            return True
        else:
            print(f"❌ API Status: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ API non accessible: {e}")
        print("💡 Assurez-vous que l'API est démarrée: python api/ddos_api.py")
        return False

def monitor_alerts():
    """Surveille les alertes en temps réel"""
    import requests
    
    print("\n📡 Surveillance des alertes récentes...")
    
    try:
        response = requests.get('http://localhost:5000/api/recent-alerts?limit=10', timeout=5)
        if response.status_code == 200:
            data = response.json()
            alerts = data['alerts']
            
            if alerts:
                print(f"✅ {len(alerts)} alertes trouvées:")
                for alert in alerts[-5:]:  # Afficher les 5 dernières
                    print(f"   - {alert['timestamp']}: {alert['attack_type']} "
                          f"(score: {alert.get('model_score', 0):.2f})")
            else:
                print("ℹ️  Aucune alerte pour le moment")
            
            return True
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return False

def main():
    """Fonction principale"""
    print("="*60)
    print("TEST DE RÉCEPTION ET ANALYSE DES DONNÉES")
    print("="*60)
    
    # 1. Vérifier l'API
    api_ok = test_api_response()
    
    if not api_ok:
        print("\n⚠️  L'API n'est pas démarrée.")
        print("📝 Commande pour démarrer l'API:")
        print("   python api/ddos_api.py")
        return
    
    # 2. Créer un fichier de test
    print("\n" + "="*60)
    csv_file = create_test_csv()
    
    # 3. Attendre que l'API traite le fichier
    print("\n⏱️  Attente du traitement par l'API (10 secondes)...")
    time.sleep(10)
    
    # 4. Vérifier les alertes
    print("\n" + "="*60)
    monitor_alerts()
    
    print("\n" + "="*60)
    print("✅ TEST TERMINÉ")
    print("="*60)
    print("\n📝 Pour voir les résultats en temps réel:")
    print("   1. Ouvrez le Dashboard: http://localhost:3000")
    print("   2. Les alertes s'afficheront automatiquement")
    print(f"   3. Fichier de test créé: {csv_file}")

if __name__ == '__main__':
    main()
