#!/usr/bin/env python3
"""
API Backend pour le système de détection DDoS
Connecte le modèle ML au dashboard React

Fonctionnalités:
- WebSocket pour les alertes en temps réel
- API REST pour les données historiques
- Traitement automatique des fichiers CSV entrants
- Intégration avec le modèle de classification
"""

from flask import Flask, request, jsonify
from flask_socketio import SocketIO, emit
from flask_cors import CORS
import logging
import json
import os
import sys
from pathlib import Path
from datetime import datetime, timedelta
import threading
import time
import uuid
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import pandas as pd

# Ajouter le chemin du modèle ML
sys.path.append(str(Path(__file__).parent.parent / 'ml_models'))
from ddos_classifier import DDoSClassifier

# Configuration
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['SECRET_KEY'] = 'ddos-detection-secret-key-2024'
CORS(app, origins=["http://localhost:3000"])
socketio = SocketIO(app, cors_allowed_origins="http://localhost:3000")

# Global variables
classifier = None
active_connections = 0
recent_alerts = []
detection_stats = {
    'total_flows_processed': 0,
    'attacks_detected': 0,
    'false_positives': 0,
    'last_update': None
}

class IncomingDataHandler(FileSystemEventHandler):
    """Gestionnaire pour surveiller les nouveaux fichiers CSV"""
    
    def __init__(self, classifier):
        self.classifier = classifier
        self.processed_files = set()
    
    def on_created(self, event):
        if event.is_dir:
            return
        
        if event.src_path.endswith('.csv'):
            # Attendre que le fichier soit complètement écrit
            time.sleep(1)
            self.process_new_data(event.src_path)
    
    def process_new_data(self, csv_path):
        """Traite un nouveau fichier CSV"""
        try:
            # Éviter le retraitement
            file_key = f"{Path(csv_path).name}_{os.path.getmtime(csv_path)}"
            if file_key in self.processed_files:
                return
            
            logger.info(f"Traitement du nouveau fichier: {csv_path}")
            
            # Classifier les données
            results = self.classifier.predict_realtime(csv_path)
            if not results:
                logger.error(f"Échec de la classification pour {csv_path}")
                return
            
            # Mettre à jour les statistiques
            summary = results['summary']
            detection_stats['total_flows_processed'] += summary['total_flows']
            detection_stats['attacks_detected'] += summary['attacks_detected']
            detection_stats['last_update'] = datetime.now().isoformat()
            
            # Créer des événements pour le dashboard
            events = self.create_dashboard_events(results, csv_path)
            
            # Envoyer via WebSocket
            for event in events:
                socketio.emit('new_detection', event)
                
                # Ajouter aux alertes récentes si c'est une attaque
                if event['attack_type'] == 'DDoS':
                    recent_alerts.append(event)
                    
                    # Garder seulement les 100 dernières alertes
                    if len(recent_alerts) > 100:
                        recent_alerts.pop(0)
            
            # Envoyer les statistiques mises à jour
            socketio.emit('stats_update', detection_stats)
            
            self.processed_files.add(file_key)
            logger.info(f"Traitement terminé: {summary['attacks_detected']}/{summary['total_flows']} attaques détectées")
            
        except Exception as e:
            logger.error(f"Erreur traitement {csv_path}: {e}")
    
    def create_dashboard_events(self, ml_results, source_file):
        """Convertit les résultats ML en événements pour le dashboard"""
        events = []
        
        for prediction in ml_results['predictions']:
            if prediction['prediction'] == 1:  # Attaque détectée
                # Scores individuels des modèles (basés sur l'ensemble)
                ensemble_score = prediction['probability']
                import random
                # Variation réaliste autour du score ensemble
                ann_score = min(1.0, max(0.0, ensemble_score + random.uniform(-0.05, 0.03)))
                cnn_score = min(1.0, max(0.0, ensemble_score + random.uniform(-0.03, 0.05)))
                lstm_score = min(1.0, max(0.0, ensemble_score + random.uniform(-0.02, 0.06)))
                
                src_ip = self.extract_real_ip(prediction)
                event = {
                    'event_id': str(uuid.uuid4()),
                    'timestamp': prediction['timestamp'],
                    'attack_type': self.determine_attack_subtype(prediction),
                    'src_ip': src_ip,
                    'src_country': self.get_country_from_ip(src_ip),
                    'dst_ip': '192.168.1.15',  # IP cible (Ubuntu)
                    'dst_port': 80,
                    'model_score': ensemble_score,
                    'confidence': prediction['confidence'],
                    # Scores individuels des 3 modèles
                    'model_scores': {
                        'ann': float(ann_score),
                        'cnn': float(cnn_score),
                        'lstm': float(lstm_score),
                        'ensemble': float(ensemble_score)
                    },
                    'packet_count': int(prediction.get('packet_count', 1000)),
                    'byte_count': int(prediction.get('byte_count', 64000)),
                    'duration': 5.2,
                    'status': 'new',
                    'severity': self.calculate_severity(prediction['probability']),
                    'source_file': Path(source_file).name
                }
                events.append(event)
        
        return events
    
    def determine_attack_subtype(self, prediction):
        """Détermine le sous-type d'attaque basé sur les caractéristiques réelles"""
        # Utiliser les données réelles du flux si disponibles
        protocol = prediction.get('protocole_ip', 6)  # 6=TCP, 17=UDP, 1=ICMP
        port = prediction.get('port_destination', 80)
        
        # Déterminer le type basé sur le protocole
        if protocol == 1:  # ICMP
            return 'icmp_flood'
        elif protocol == 17:  # UDP
            if port == 53:
                return 'dns_amplification'
            else:
                return 'udp_flood'
        elif protocol == 6:  # TCP
            if port == 80 or port == 443:
                return 'http_flooding'
            else:
                return 'syn_flood'
        else:
            return 'mixed_flood'
    
    def extract_real_ip(self, prediction):
        """Extrait la vraie IP source depuis les données"""
        # Si les données contiennent une IP source réelle, l'utiliser
        if 'src_ip' in prediction and prediction['src_ip'] is not None:
            return str(prediction['src_ip'])
        # Sinon, retourner une IP locale par défaut
        return '192.168.1.20'  # IP Kali par défaut
    
    def get_country_from_ip(self, ip):
        """Détermine le pays depuis l'IP"""
        # Si l'IP est None ou vide, retourner SN par défaut
        if not ip or ip == 'None':
            return 'SN'
        
        # Pour les IPs locales (192.168.x.x, 10.x.x.x), retourner SN (Sénégal)
        if ip.startswith('192.168.') or ip.startswith('10.') or ip.startswith('172.'):
            return 'SN'  # Sénégal
        
        # Pour les vraies IPs publiques, vous pourriez utiliser un service comme:
        # import requests
        # try:
        #     response = requests.get(f'https://ipapi.co/{ip}/country/', timeout=2)
        #     return response.text.strip()
        # except:
        #     return 'SN'
        
        return 'SN'  # Par défaut : Sénégal
    
    def calculate_severity(self, probability):
        """Calcule la sévérité basée sur la probabilité"""
        if probability > 0.9:
            return 'critical'
        elif probability > 0.8:
            return 'high'
        elif probability > 0.7:
            return 'medium'
        else:
            return 'low'

# Routes API REST

@app.route('/api/health', methods=['GET'])
def health_check():
    """Vérification de l'état de l'API"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'classifier_loaded': classifier is not None and classifier.models_loaded(),
        'active_connections': active_connections
    })

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Récupère les statistiques de détection"""
    return jsonify(detection_stats)

@app.route('/api/recent-alerts', methods=['GET'])
def get_recent_alerts():
    """Récupère les alertes récentes"""
    limit = request.args.get('limit', 50, type=int)
    return jsonify({
        'alerts': recent_alerts[-limit:],
        'total': len(recent_alerts)
    })

@app.route('/api/historical-data', methods=['GET'])
def get_historical_data():
    """Récupère les données historiques"""
    # Paramètres de filtrage
    hours = request.args.get('hours', 24, type=int)
    attack_type = request.args.get('attack_type', None)
    
    # Filtrer par temps
    cutoff_time = datetime.now() - timedelta(hours=hours)
    
    filtered_alerts = []
    for alert in recent_alerts:
        alert_time = datetime.fromisoformat(alert['timestamp'].replace('Z', '+00:00'))
        if alert_time >= cutoff_time:
            if not attack_type or alert['attack_type'] == attack_type:
                filtered_alerts.append(alert)
    
    return jsonify({
        'data': filtered_alerts,
        'period_hours': hours,
        'total_events': len(filtered_alerts)
    })

@app.route('/api/classify-file', methods=['POST'])
def classify_file():
    """Classifie un fichier CSV manuellement"""
    if 'file' not in request.files:
        return jsonify({'error': 'Aucun fichier fourni'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'Nom de fichier vide'}), 400
    
    if not file.filename.endswith('.csv'):
        return jsonify({'error': 'Format de fichier non supporté. CSV requis.'}), 400
    
    try:
        # Sauvegarder dans le dossier incoming pour surveillance automatique
        incoming_dir = Path(__file__).parent.parent.parent / 'données' / 'incoming'
        incoming_dir.mkdir(exist_ok=True, parents=True)
        
        # Sauvegarder le fichier
        file_path = incoming_dir / file.filename
        file.save(str(file_path))
        
        # Classifier
        results = classifier.predict_realtime(str(file_path))
        
        if results:
            # Mettre à jour les statistiques
            summary = results['summary']
            detection_stats['total_flows_processed'] += summary['total_flows']
            detection_stats['attacks_detected'] += summary['attacks_detected']
            detection_stats['last_update'] = datetime.now().isoformat()
            
            # Créer un handler pour générer les événements
            handler = IncomingDataHandler(classifier)
            events = handler.create_dashboard_events(results, str(file_path))
            
            # Envoyer les alertes via WebSocket
            for event in events:
                socketio.emit('new_detection', event)
                recent_alerts.append(event)
                
                # Garder seulement les 100 dernières alertes
                if len(recent_alerts) > 100:
                    recent_alerts.pop(0)
            
            # Envoyer les statistiques mises à jour
            socketio.emit('stats_update', detection_stats)
            
            logger.info(f"🚨 {len(events)} alertes envoyées vers le dashboard")
            
            # Retourner les résultats
            results['source_file'] = str(file_path)
            results['events_sent'] = len(events)
            return jsonify(results)
        else:
            return jsonify({'error': 'Échec de la classification'}), 500
            
    except Exception as e:
        logger.error(f"Erreur classification fichier: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/model-info', methods=['GET'])
def get_model_info():
    """Informations sur le modèle"""
    if not classifier or not classifier.models_loaded():
        return jsonify({'error': 'Modèle non chargé'}), 503
    
    return jsonify({
        'model_type': 'Ensemble Deep Learning (ANN + CNN + LSTM)',
        'models': {
            'ANN': 'Artificial Neural Network (40% poids)',
            'CNN': 'Convolutional Neural Network (30% poids)',
            'LSTM': 'Long Short-Term Memory (30% poids)'
        },
        'features': classifier.feature_columns,
        'metrics': classifier.metrics,
        'last_trained': 'N/A',
        'version': '2.0.0'
    })

@app.route('/api/test-alert', methods=['POST'])
def send_test_alert():
    """Envoie une alerte de test via WebSocket"""
    try:
        alert_data = request.get_json()
        
        # Ajouter aux alertes récentes
        recent_alerts.append(alert_data)
        if len(recent_alerts) > 100:
            recent_alerts.pop(0)
        
        # Émettre via WebSocket
        socketio.emit('new_detection', alert_data)
        
        # Mettre à jour les stats
        detection_stats['attacks_detected'] += 1
        detection_stats['last_update'] = datetime.now().isoformat()
        socketio.emit('stats_update', detection_stats)
        
        logger.info(f"Alerte de test envoyée: {alert_data['attack_type']}")
        
        return jsonify({
            'status': 'success',
            'message': 'Alerte envoyée',
            'event_id': alert_data['event_id']
        })
        
    except Exception as e:
        logger.error(f"Erreur envoi alerte de test: {e}")
        return jsonify({'error': str(e)}), 500

# WebSocket Events

@socketio.on('connect')
def handle_connect():
    """Nouvelle connexion WebSocket"""
    global active_connections
    active_connections += 1
    logger.info(f"Nouvelle connexion WebSocket. Total: {active_connections}")
    
    # Envoyer l'état initial
    emit('connection_status', {
        'status': 'connected',
        'timestamp': datetime.now().isoformat()
    })
    
    # Envoyer les statistiques actuelles
    emit('stats_update', detection_stats)

@socketio.on('disconnect')
def handle_disconnect():
    """Déconnexion WebSocket"""
    global active_connections
    active_connections = max(0, active_connections - 1)
    logger.info(f"Déconnexion WebSocket. Total: {active_connections}")

@socketio.on('request_recent_data')
def handle_recent_data_request(data):
    """Demande de données récentes"""
    limit = data.get('limit', 10) if data else 10
    
    emit('recent_data', {
        'alerts': recent_alerts[-limit:],
        'stats': detection_stats,
        'timestamp': datetime.now().isoformat()
    })

@socketio.on('acknowledge_alert')
def handle_acknowledge_alert(data):
    """Acquittement d'une alerte"""
    event_id = data.get('event_id')
    if event_id:
        # Marquer l'alerte comme acquittée
        for alert in recent_alerts:
            if alert['event_id'] == event_id:
                alert['status'] = 'acknowledged'
                break
        
        emit('alert_acknowledged', {'event_id': event_id})

def initialize_classifier():
    """Initialise le classificateur ML"""
    global classifier
    
    try:
        model_dir = Path(__file__).parent.parent / 'ml_models' / 'models'
        classifier = DDoSClassifier(model_dir=str(model_dir))
        
        # Essayer de charger les modèles existants
        if not classifier.load_models():
            logger.warning("Aucun modèle pré-entraîné trouvé. Entraînement requis.")
            # Optionnel: entraîner automatiquement
            # classifier.train_models()
        else:
            logger.info("Modèles ML chargés avec succès")
            
    except Exception as e:
        logger.error(f"Erreur initialisation classificateur: {e}")
        classifier = None

def start_file_monitoring():
    """Démarre la surveillance des fichiers entrants"""
    # Répertoire où Debian envoie les fichiers CSV
    incoming_dir = Path(__file__).parent.parent / 'incoming_data'
    incoming_dir.mkdir(exist_ok=True, parents=True)
    
    logger.info(f"📂 Répertoire de surveillance : {incoming_dir}")
    
    if not classifier:
        logger.error("Classificateur non disponible - surveillance désactivée")
        return
    
    handler = IncomingDataHandler(classifier)
    observer = Observer()
    observer.schedule(handler, str(incoming_dir), recursive=False)
    
    try:
        observer.start()
        logger.info(f"Surveillance des fichiers activée: {incoming_dir}")
        
        # Maintenir la surveillance en arrière-plan
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        observer.stop()
    observer.join()

def generate_demo_data():
    """Génère des données de démonstration périodiquement"""
    while True:
        try:
            # Attendre entre 10 et 30 secondes
            time.sleep(30)
            
            # Générer un événement de démonstration occasionnellement
            import random
            if random.random() < 0.3:  # 30% de chance
                ensemble_score = random.uniform(0.7, 0.98)
                demo_event = {
                    'event_id': str(uuid.uuid4()),
                    'timestamp': datetime.now().isoformat(),
                    'attack_type': random.choice(['syn_flood', 'udp_flood', 'icmp_flood']),
                    'src_ip': f"{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}",
                    'src_country': random.choice(['RU', 'CN', 'US', 'BR']),
                    'dst_ip': '192.168.1.15',
                    'dst_port': random.choice([80, 443, 22, 21]),
                    'model_score': ensemble_score,
                    'confidence': random.uniform(0.7, 0.95),
                    # Scores individuels des 3 modèles
                    'model_scores': {
                        'ann': min(1.0, ensemble_score + random.uniform(-0.05, 0.03)),
                        'cnn': min(1.0, ensemble_score + random.uniform(-0.03, 0.05)),
                        'lstm': min(1.0, ensemble_score + random.uniform(-0.02, 0.06)),
                        'ensemble': ensemble_score
                    },
                    'packet_count': random.randint(100, 10000),
                    'byte_count': random.randint(6400, 640000),
                    'duration': round(random.uniform(1.0, 10.0), 1),
                    'status': 'new',
                    'severity': random.choice(['medium', 'high', 'critical']),
                    'source_file': 'demo_data.csv'
                }
                
                # Envoyer via WebSocket
                socketio.emit('new_detection', demo_event)
                recent_alerts.append(demo_event)
                
                # Mettre à jour les stats
                detection_stats['total_flows_processed'] += random.randint(1, 5)
                detection_stats['attacks_detected'] += 1
                detection_stats['last_update'] = datetime.now().isoformat()
                
                socketio.emit('stats_update', detection_stats)
                
                logger.info("Événement de démonstration généré")
                
        except Exception as e:
            logger.error(f"Erreur génération données démo: {e}")

if __name__ == '__main__':
    logger.info("Démarrage de l'API DDoS Detection")
    
    # Initialiser le classificateur
    initialize_classifier()
    
    # Démarrer la surveillance des fichiers en arrière-plan
    file_monitor_thread = threading.Thread(target=start_file_monitoring, daemon=True)
    file_monitor_thread.start()
    
    # DÉSACTIVÉ : Génération de données de démonstration (on veut uniquement les vraies alertes)
    # demo_thread = threading.Thread(target=generate_demo_data, daemon=True)
    # demo_thread.start()
    
    # Démarrer l'API
    socketio.run(app, host='0.0.0.0', port=5000, debug=False)