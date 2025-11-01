#!/usr/bin/env python3
"""
Script de transfert CSV Debian → Windows
Envoie automatiquement les fichiers CSV convertis vers l'API Windows

Installation requise sur Debian:
    pip3 install requests watchdog
"""

import os
import sys
import time
import requests
from pathlib import Path
from datetime import datetime
import logging
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import json

# Configuration
WINDOWS_API_URL = "http://192.168.1.9:5000"  # IP Windows
CSV_WATCH_DIR = "/home/user/csv_output"     # Répertoire avec les CSV
SENT_LOG_FILE = "/home/user/sent_files.log" # Log des fichiers envoyés

# Configuration logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class CSVSender:
    """Envoi automatique des CSV vers l'API Windows"""
    
    def __init__(self, api_url, watch_dir):
        self.api_url = api_url
        self.watch_dir = Path(watch_dir)
        self.sent_files = self.load_sent_log()
        
    def load_sent_log(self):
        """Charge la liste des fichiers déjà envoyés"""
        try:
            if Path(SENT_LOG_FILE).exists():
                with open(SENT_LOG_FILE, 'r') as f:
                    return set(line.strip() for line in f)
            return set()
        except Exception as e:
            logger.warning(f"Erreur chargement log: {e}")
            return set()
    
    def mark_as_sent(self, file_path):
        """Marque un fichier comme envoyé"""
        try:
            with open(SENT_LOG_FILE, 'a') as f:
                f.write(f"{file_path}\n")
            self.sent_files.add(str(file_path))
        except Exception as e:
            logger.error(f"Erreur écriture log: {e}")
    
    def check_api_health(self):
        """Vérifie que l'API Windows est accessible"""
        try:
            response = requests.get(
                f"{self.api_url}/api/health",
                timeout=5
            )
            return response.status_code == 200
        except requests.exceptions.RequestException:
            return False
    
    def send_csv_file(self, csv_path):
        """Envoie un fichier CSV vers l'API Windows"""
        try:
            csv_path = Path(csv_path)
            
            # Vérifier si déjà envoyé
            if str(csv_path) in self.sent_files:
                logger.debug(f"Fichier déjà envoyé: {csv_path.name}")
                return True
            
            logger.info(f"📤 Envoi de {csv_path.name} vers Windows...")
            
            # Méthode 1: Envoi du fichier CSV directement
            with open(csv_path, 'rb') as f:
                files = {'file': (csv_path.name, f, 'text/csv')}
                
                response = requests.post(
                    f"{self.api_url}/api/classify-file",
                    files=files,
                    timeout=60
                )
            
            if response.status_code == 200:
                result = response.json()
                logger.info(f"✅ Envoyé avec succès: {csv_path.name}")
                logger.info(f"   Résultat: {result.get('summary', {})}")
                
                self.mark_as_sent(csv_path)
                return True
            else:
                logger.error(f"❌ Erreur {response.status_code}: {response.text}")
                return False
                
        except requests.exceptions.Timeout:
            logger.error(f"⏱️  Timeout lors de l'envoi de {csv_path.name}")
            return False
        except requests.exceptions.ConnectionError:
            logger.error(f"🔌 Impossible de se connecter à {self.api_url}")
            return False
        except Exception as e:
            logger.error(f"❌ Erreur envoi {csv_path.name}: {e}")
            return False
    
    def process_existing_files(self):
        """Traite tous les fichiers CSV existants"""
        csv_files = list(self.watch_dir.glob("*.csv"))
        
        if not csv_files:
            logger.info("Aucun fichier CSV à traiter")
            return
        
        logger.info(f"📁 {len(csv_files)} fichiers CSV trouvés")
        
        for csv_file in csv_files:
            # Ignorer les fichiers temporaires
            if csv_file.name.startswith('temp_'):
                continue
            
            self.send_csv_file(csv_file)
            time.sleep(1)  # Petit délai entre les envois

class CSVFileHandler(FileSystemEventHandler):
    """Gestionnaire d'événements pour surveiller les nouveaux CSV"""
    
    def __init__(self, sender):
        self.sender = sender
        super().__init__()
    
    def on_created(self, event):
        """Appelé quand un nouveau fichier est créé"""
        if event.is_directory:
            return
        
        if event.src_path.endswith('.csv') and not Path(event.src_path).name.startswith('temp_'):
            # Attendre que le fichier soit complètement écrit
            time.sleep(2)
            self.sender.send_csv_file(event.src_path)

def main():
    """Point d'entrée principal"""
    print("╔═══════════════════════════════════════════════════════════╗")
    print("║  📤 Transfert CSV Debian → Windows                       ║")
    print("║  Debian Superviseur (192.168.1.30)                       ║")
    print("║  → Windows Dashboard (192.168.1.9)                       ║")
    print("╚═══════════════════════════════════════════════════════════╝")
    print()
    
    # Créer le sender
    sender = CSVSender(WINDOWS_API_URL, CSV_WATCH_DIR)
    
    # Vérifier la connectivité avec l'API Windows
    logger.info("🔍 Vérification de la connexion avec l'API Windows...")
    
    retries = 0
    max_retries = 5
    while retries < max_retries:
        if sender.check_api_health():
            logger.info(f"✅ API Windows accessible sur {WINDOWS_API_URL}")
            break
        else:
            retries += 1
            logger.warning(f"⚠️  API Windows non accessible (tentative {retries}/{max_retries})")
            time.sleep(5)
    
    if retries >= max_retries:
        logger.error(f"❌ Impossible de joindre l'API Windows sur {WINDOWS_API_URL}")
        logger.error("   Assurez-vous que l'API est lancée et que le firewall autorise le port 5000")
        sys.exit(1)
    
    # Traiter les fichiers existants
    logger.info("📂 Traitement des fichiers CSV existants...")
    sender.process_existing_files()
    
    # Démarrer la surveillance du répertoire
    logger.info(f"👀 Surveillance du répertoire: {CSV_WATCH_DIR}")
    logger.info("   (Appuyez sur Ctrl+C pour arrêter)")
    
    event_handler = CSVFileHandler(sender)
    observer = Observer()
    observer.schedule(event_handler, str(sender.watch_dir), recursive=False)
    observer.start()
    
    try:
        while True:
            time.sleep(10)
            
            # Vérifier périodiquement la connexion
            if not sender.check_api_health():
                logger.warning("⚠️  Perte de connexion avec l'API Windows")
    
    except KeyboardInterrupt:
        logger.info("\n⏹️  Arrêt de la surveillance")
        observer.stop()
    
    observer.join()

if __name__ == "__main__":
    main()
