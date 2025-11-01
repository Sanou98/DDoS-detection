#!/usr/bin/env python3
"""
Script de test pour générer des alertes DDoS vers le dashboard
Simule l'envoi d'alertes avec scores des modèles ANN, CNN, LSTM
"""

import requests
import time
import random
from datetime import datetime
import uuid

API_URL = "http://localhost:5000"

def generate_test_alert():
    """Génère une alerte de test réaliste"""
    
    attack_types = ['UDP_flood', 'SYN_flood', 'HTTP_flooding', 'DNS_amplification', 'ICMP_flood']
    countries = ['RU', 'CN', 'US', 'BR', 'IN', 'KR', 'DE', 'FR', 'UK', 'IT']
    
    # Score ensemble de base
    ensemble_score = random.uniform(0.75, 0.99)
    
    # Variation pour chaque modèle
    ann_score = min(1.0, max(0.0, ensemble_score + random.uniform(-0.05, 0.03)))
    cnn_score = min(1.0, max(0.0, ensemble_score + random.uniform(-0.03, 0.05)))
    lstm_score = min(1.0, max(0.0, ensemble_score + random.uniform(-0.02, 0.06)))
    
    alert = {
        'event_id': str(uuid.uuid4()),
        'timestamp': datetime.now().isoformat(),
        'attack_type': random.choice(attack_types),
        'src_ip': f"{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}",
        'src_country': random.choice(countries),
        'src_asn': f"AS{random.randint(10000, 99999)}",
        'dst_ip': '192.168.1.15',
        'dst_port': random.choice([80, 443, 53, 22, 3389]),
        'protocol': random.choice(['UDP', 'TCP', 'HTTP', 'ICMP']),
        'packet_rate': random.randint(5000, 500000),
        'byte_rate': random.randint(100000, 50000000),
        'flow_hash': f"flow_{uuid.uuid4().hex[:8]}",
        'model_score': ensemble_score,
        'status': 'new',
        'model_scores': {
            'ann': ann_score,
            'cnn': cnn_score,
            'lstm': lstm_score,
            'ensemble': ensemble_score
        },
        'meta': {
            'notes': 'Alerte de test générée automatiquement'
        }
    }
    
    return alert

def send_alert_via_socketio(alert):
    """Envoie une alerte via l'endpoint de test de l'API"""
    try:
        # Utiliser l'endpoint de test de l'API si disponible
        response = requests.post(
            f"{API_URL}/api/test-alert",
            json=alert,
            timeout=5
        )
        
        if response.status_code == 200:
            return True
        else:
            print(f"❌ Erreur {response.status_code}: {response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Impossible de se connecter à l'API. Assurez-vous qu'elle est lancée sur le port 5000.")
        return False
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return False

def main():
    print("╔═══════════════════════════════════════════════════════════════╗")
    print("║  🚨 Générateur d'Alertes de Test - Dashboard DDoS           ║")
    print("╚═══════════════════════════════════════════════════════════════╝")
    print()
    
    # Vérifier que l'API est accessible
    try:
        response = requests.get(f"{API_URL}/api/health", timeout=5)
        if response.status_code == 200:
            print("✅ API Backend accessible")
            print(f"📊 Dashboard: http://localhost:3000")
            print()
        else:
            print("❌ API Backend ne répond pas correctement")
            return
    except:
        print("❌ Impossible de se connecter à l'API sur http://localhost:5000")
        print("💡 Assurez-vous de lancer l'API avec: python api/ddos_api.py")
        return
    
    print("🔄 Génération d'alertes de test toutes les 3 secondes...")
    print("   (Appuyez sur Ctrl+C pour arrêter)")
    print()
    
    count = 0
    
    try:
        while True:
            alert = generate_test_alert()
            
            # Envoyer l'alerte à l'API
            success = send_alert_via_socketio(alert)
            
            if success:
                # Afficher l'alerte générée
                count += 1
                print(f"[{count}] 🚨 {alert['attack_type']:<20} | "
                      f"Score: {alert['model_score']*100:.1f}% | "
                      f"ANN:{alert['model_scores']['ann']*100:.0f}% "
                      f"CNN:{alert['model_scores']['cnn']*100:.0f}% "
                      f"LSTM:{alert['model_scores']['lstm']*100:.0f}%")
            
            # Attendre avant la prochaine alerte
            time.sleep(3)
            
    except KeyboardInterrupt:
        print()
        print("⏹️  Arrêt du générateur d'alertes")
        print(f"📊 Total d'alertes générées: {count}")

if __name__ == "__main__":
    main()
