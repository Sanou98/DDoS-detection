#!/usr/bin/env python3
"""
Script de supervision Debian pour capture et transfert PCAP
Adresses IP mises à jour:
- Ubuntu (Cible): 192.168.1.15
- Debian (Superviseur): 192.168.1.30
- Kali (Attaquant): 192.168.1.20
- Windows (Dashboard): 192.168.1.9
"""

import os
import sys
import time
import json
import pandas as pd
import subprocess
import socket
from datetime import datetime
import argparse
import signal
import logging

# Configuration des adresses IP
CONFIG = {
    'ubuntu_target': '192.168.1.15',
    'debian_supervisor': '192.168.1.30', 
    'kali_attacker': '192.168.1.20',
    'windows_dashboard': '192.168.1.9',
    'capture_interface': 'ens33',  # À adapter selon votre interface
    'capture_duration': 60,  # secondes
    'windows_api_port': 5000,
    'pcap_dir': '/home/sanou/ddos-supervisor/captures',
    'csv_dir': '/home/sanou/ddos-supervisor/datasets',
    'log_file': '/home/sanou/ddos-supervisor/supervisor.log'
}

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(CONFIG['log_file']),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

class DDoSSupervisor:
    def __init__(self):
        self.running = True
        self.capture_process = None
        
        # Créer les dossiers nécessaires
        os.makedirs(CONFIG['pcap_dir'], exist_ok=True)
        os.makedirs(CONFIG['csv_dir'], exist_ok=True)
        
        # Gestionnaire de signal pour arrêt propre
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
    
    def signal_handler(self, signum, frame):
        """Gestionnaire pour arrêt propre"""
        logger.info(f"Signal {signum} reçu, arrêt en cours...")
        self.running = False
        if self.capture_process:
            self.capture_process.terminate()
    
    def check_connectivity(self):
        """Vérifier la connectivité avec les autres VMs"""
        logger.info("🔍 Vérification de la connectivité...")
        
        targets = {
            'Ubuntu (Cible)': CONFIG['ubuntu_target'],
            'Kali (Attaquant)': CONFIG['kali_attacker'],
            'Windows (Dashboard)': CONFIG['windows_dashboard']
        }
        
        connectivity_ok = True
        for name, ip in targets.items():
            try:
                result = subprocess.run(['ping', '-c', '1', '-W', '2', ip], 
                                      stdout=subprocess.PIPE, 
                                      stderr=subprocess.PIPE)
                if result.returncode == 0:
                    logger.info(f"✅ {name} ({ip}): OK")
                else:
                    logger.warning(f"❌ {name} ({ip}): ÉCHEC")
                    connectivity_ok = False
            except Exception as e:
                logger.error(f"Erreur ping {name}: {e}")
                connectivity_ok = False
        
        return connectivity_ok
    
    def check_interface(self):
        """Vérifier que l'interface réseau existe"""
        try:
            result = subprocess.run(['ip', 'link', 'show', CONFIG['capture_interface']], 
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            if result.returncode == 0:
                logger.info(f"✅ Interface {CONFIG['capture_interface']}: OK")
                return True
            else:
                logger.error(f"❌ Interface {CONFIG['capture_interface']}: INTROUVABLE")
                # Lister les interfaces disponibles
                result = subprocess.run(['ip', 'link', 'show'], 
                                      stdout=subprocess.PIPE, stderr=subprocess.PIPE, 
                                      universal_newlines=True)
                logger.info("Interfaces disponibles:")
                logger.info(result.stdout)
                return False
        except Exception as e:
            logger.error(f"Erreur vérification interface: {e}")
            return False
    
    def start_capture(self, output_file, duration=None):
        """Démarrer la capture de paquets avec tcpdump"""
        if not duration:
            duration = CONFIG['capture_duration']
        
        logger.info(f"🎯 Démarrage capture sur {CONFIG['capture_interface']} vers {output_file}")
        logger.info(f"⏱️  Durée: {duration} secondes")
        
        # Filtre pour capturer le trafic vers/depuis Ubuntu (cible)
        filter_expression = f"host {CONFIG['ubuntu_target']}"
        
        cmd = [
            'sudo', 'tcpdump',
            '-i', CONFIG['capture_interface'],
            '-w', output_file,
            '-G', str(duration),  # Rotation après X secondes
            '-W', '1',            # Un seul fichier
            filter_expression
        ]
        
        try:
            logger.info(f"Commande: {' '.join(cmd)}")
            self.capture_process = subprocess.Popen(cmd, 
                                                   stdout=subprocess.PIPE, 
                                                   stderr=subprocess.PIPE)
            
            # Attendre la fin de la capture
            stdout, stderr = self.capture_process.communicate(timeout=duration + 10)
            
            if self.capture_process.returncode == 0:
                logger.info(f"✅ Capture terminée: {output_file}")
                return True
            else:
                logger.error(f"❌ Erreur capture: {stderr.decode()}")
                return False
                
        except subprocess.TimeoutExpired:
            logger.info("⏱️  Timeout capture, arrêt forcé")
            self.capture_process.kill()
            return True
        except Exception as e:
            logger.error(f"Erreur démarrage capture: {e}")
            return False
        finally:
            self.capture_process = None
    
    def pcap_to_csv(self, pcap_file, csv_file):
        """Convertir PCAP en CSV avec tshark"""
        logger.info(f"🔄 Conversion {pcap_file} -> {csv_file}")
        
        # Champs à extraire (adaptés pour la détection DDoS)
        fields = [
            'frame.time_epoch',
            'ip.src',
            'ip.dst', 
            'ip.proto',
            'ip.len',
            'tcp.srcport',
            'tcp.dstport',
            'tcp.flags',
            'udp.srcport',
            'udp.dstport',
            'frame.len',
            'ip.ttl',
            'tcp.window_size',
            'frame.time_delta'
        ]
        
        cmd = [
            'tshark',
            '-r', pcap_file,
            '-T', 'fields',
            '-e', '-e'.join([''] + fields),  # Ajouter -e devant chaque champ
            '-E', 'header=y',
            '-E', 'separator=,',
            '-E', 'quote=d',
            '-E', 'occurrence=f'
        ]
        
        # Corriger la commande
        cmd = ['tshark', '-r', pcap_file, '-T', 'fields', '-E', 'header=y', 
               '-E', 'separator=,', '-E', 'quote=d', '-E', 'occurrence=f']
        
        for field in fields:
            cmd.extend(['-e', field])
        
        try:
            logger.info(f"Commande tshark: {' '.join(cmd)}")
            with open(csv_file, 'w') as f:
                result = subprocess.run(cmd, stdout=f, stderr=subprocess.PIPE, 
                                      universal_newlines=True)
            
            if result.returncode == 0:
                # Vérifier que le fichier CSV n'est pas vide
                if os.path.getsize(csv_file) > 0:
                    logger.info(f"✅ Conversion réussie: {csv_file}")
                    
                    # Afficher quelques stats
                    df = pd.read_csv(csv_file)
                    logger.info(f"📊 {len(df)} paquets convertis")
                    logger.info(f"📊 Colonnes: {list(df.columns)}")
                    return True
                else:
                    logger.warning(f"⚠️  Fichier CSV vide: {csv_file}")
                    return False
            else:
                logger.error(f"❌ Erreur tshark: {result.stderr}")
                return False
                
        except Exception as e:
            logger.error(f"Erreur conversion PCAP->CSV: {e}")
            return False
    
    def send_to_windows(self, csv_file):
        """Envoyer le CSV à Windows via SCP"""
        logger.info(f"📤 Envoi {csv_file} vers Windows...")
        
        # Chemin de destination sur Windows
        windows_path = f"sanou@{CONFIG['windows_dashboard']}:~/Documents/MEMOIRE_M2/pratique/datasets/"
        
        cmd = [
            'scp', 
            csv_file,
            windows_path
        ]
        
        try:
            result = subprocess.run(cmd, stdout=subprocess.PIPE, 
                                  stderr=subprocess.PIPE, universal_newlines=True)
            
            if result.returncode == 0:
                logger.info(f"✅ Fichier envoyé vers Windows: {csv_file}")
                return True
            else:
                logger.error(f"❌ Erreur SCP: {result.stderr}")
                return False
                
        except Exception as e:
            logger.error(f"Erreur envoi SCP: {e}")
            return False
    
    def notify_windows_api(self, csv_filename):
        """Notifier l'API Windows qu'un nouveau dataset est disponible"""
        try:
            import requests
            
            api_url = f"http://{CONFIG['windows_dashboard']}:{CONFIG['windows_api_port']}/api/new-dataset"
            
            data = {
                'filename': csv_filename,
                'timestamp': datetime.now().isoformat(),
                'source': 'debian-supervisor',
                'target_ip': CONFIG['ubuntu_target']
            }
            
            response = requests.post(api_url, json=data, timeout=10)
            
            if response.status_code == 200:
                logger.info("✅ API Windows notifiée")
                return True
            else:
                logger.warning(f"⚠️  API Response: {response.status_code}")
                return False
                
        except Exception as e:
            logger.warning(f"Notification API échouée: {e}")
            return False
    
    def run_capture_cycle(self):
        """Exécuter un cycle complet: capture -> conversion -> envoi"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        pcap_file = os.path.join(CONFIG['pcap_dir'], f'capture_{timestamp}.pcap')
        csv_file = os.path.join(CONFIG['csv_dir'], f'dataset_{timestamp}.csv')
        
        logger.info(f"🔄 Début cycle de capture: {timestamp}")
        
        # 1. Capture PCAP
        if not self.start_capture(pcap_file):
            logger.error("❌ Échec capture PCAP")
            return False
        
        # Vérifier que le fichier PCAP existe et n'est pas vide
        if not os.path.exists(pcap_file) or os.path.getsize(pcap_file) == 0:
            logger.warning("⚠️  Fichier PCAP vide ou inexistant")
            return False
        
        # 2. Conversion CSV
        if not self.pcap_to_csv(pcap_file, csv_file):
            logger.error("❌ Échec conversion CSV")
            return False
        
        # 3. Envoi vers Windows
        if self.send_to_windows(csv_file):
            logger.info("✅ Cycle complet réussi")
            
            # 4. Notification API (optionnelle)
            csv_filename = os.path.basename(csv_file)
            self.notify_windows_api(csv_filename)
            
            return True
        else:
            logger.error("❌ Échec envoi vers Windows")
            return False
    
    def run_continuous(self, interval=120):
        """Mode de surveillance continu"""
        logger.info(f"🚀 Démarrage surveillance continue (intervalle: {interval}s)")
        
        cycle_count = 0
        while self.running:
            cycle_count += 1
            logger.info(f"=== Cycle #{cycle_count} ===")
            
            try:
                self.run_capture_cycle()
            except Exception as e:
                logger.error(f"Erreur cycle {cycle_count}: {e}")
            
            if self.running:
                logger.info(f"⏱️  Pause {interval}s avant prochain cycle...")
                time.sleep(interval)
        
        logger.info("🛑 Surveillance arrêtée")

def main():
    parser = argparse.ArgumentParser(description='Superviseur DDoS Debian')
    parser.add_argument('--mode', choices=['test', 'single', 'capture', 'continuous'], 
                       default='test', help='Mode de fonctionnement (capture = alias de single)')
    parser.add_argument('--duration', type=int, default=60, 
                       help='Durée de capture (secondes)')
    parser.add_argument('--interval', type=int, default=120,
                       help='Intervalle entre captures (mode continu)')
    
    args = parser.parse_args()
    
    supervisor = DDoSSupervisor()
    
    if args.mode == 'test':
        logger.info("🧪 Mode test - Vérification de la configuration")
        connectivity_ok = supervisor.check_connectivity()
        interface_ok = supervisor.check_interface()
        
        if connectivity_ok and interface_ok:
            logger.info("✅ Configuration OK - Prêt pour la surveillance")
        else:
            logger.error("❌ Configuration incomplète")
            return 1
    
    elif args.mode == 'single' or args.mode == 'capture':
        logger.info("🎯 Mode capture unique")
        CONFIG['capture_duration'] = args.duration
        
        if supervisor.run_capture_cycle():
            logger.info("✅ Capture unique réussie")
        else:
            logger.error("❌ Échec capture unique")
            return 1
    
    elif args.mode == 'continuous':
        logger.info("🔄 Mode surveillance continue")
        CONFIG['capture_duration'] = args.duration
        supervisor.run_continuous(args.interval)
    
    return 0

if __name__ == '__main__':
    sys.exit(main())