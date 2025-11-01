#!/usr/bin/env python3
"""
Script de conversion PCAP vers CSV pour le système de détection DDoS
Ce script doit être exécuté sur la machine Debian superviseur

Fonctionnalités:
- Surveille un dossier pour les nouveaux fichiers PCAP
- Extrait les features réseau compatibles avec le modèle ML
- Convertit au format CSV requis pour la classification
- Transfère les données vers la machine Windows
"""

import os
import sys
import time
import logging
import argparse
import pandas as pd
import numpy as np
from scapy.all import *
from pathlib import Path
import json
from datetime import datetime
import hashlib
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import threading
import subprocess
from collections import defaultdict
import socket

# Configuration des logs
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/tmp/pcap_converter.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class PcapAnalyzer:
    """Analyseur de paquets PCAP pour extraction des features DDoS"""
    
    def __init__(self):
        self.flows = defaultdict(lambda: {
            'packets': [],
            'start_time': None,
            'end_time': None,
            'total_packets': 0,
            'total_bytes': 0,
            'protocol': None,
            'flags': defaultdict(int)
        })
        
        # Features compatibles avec votre modèle ML
        self.feature_columns = [
            'horodatage', 'port_destination', 'protocole_ip', 'durée_flux_sec',
            'nombre_paquets', 'nombre_octets', 'paquets_par_seconde', 
            'octets_par_seconde', 'hash_1'
        ]
    
    def create_flow_id(self, packet):
        """Crée un ID unique pour identifier les flux"""
        try:
            if IP in packet:
                src_ip = packet[IP].src
                dst_ip = packet[IP].dst
                protocol = packet[IP].proto
                
                src_port = 0
                dst_port = 0
                
                if TCP in packet:
                    src_port = packet[TCP].sport
                    dst_port = packet[TCP].dport
                elif UDP in packet:
                    src_port = packet[UDP].sport
                    dst_port = packet[UDP].dport
                
                # Créer un flow ID bidirectionnel
                flow_tuple = tuple(sorted([(src_ip, src_port), (dst_ip, dst_port)]))
                flow_id = f"{flow_tuple[0][0]}:{flow_tuple[0][1]}-{flow_tuple[1][0]}:{flow_tuple[1][1]}:{protocol}"
                
                return flow_id, dst_port, protocol
            return None, 0, 0
        except:
            return None, 0, 0
    
    def extract_tcp_flags(self, packet):
        """Extrait les drapeaux TCP"""
        flags = defaultdict(int)
        if TCP in packet:
            tcp_flags = packet[TCP].flags
            flags['FIN'] = 1 if tcp_flags & 0x01 else 0
            flags['SYN'] = 1 if tcp_flags & 0x02 else 0
            flags['RST'] = 1 if tcp_flags & 0x04 else 0
            flags['PSH'] = 1 if tcp_flags & 0x08 else 0
            flags['ACK'] = 1 if tcp_flags & 0x10 else 0
            flags['URG'] = 1 if tcp_flags & 0x20 else 0
        return flags
    
    def analyze_pcap(self, pcap_file):
        """Analyse le fichier PCAP et extrait les features"""
        logger.info(f"Analyse du fichier PCAP: {pcap_file}")
        
        try:
            packets = rdpcap(pcap_file)
            logger.info(f"Nombre total de paquets: {len(packets)}")
            
            # Analyser chaque paquet
            for packet in packets:
                flow_id, dst_port, protocol = self.create_flow_id(packet)
                if flow_id:
                    timestamp = float(packet.time)
                    packet_size = len(packet)
                    
                    flow = self.flows[flow_id]
                    if flow['start_time'] is None:
                        flow['start_time'] = timestamp
                        flow['protocol'] = protocol
                        flow['dst_port'] = dst_port
                    
                    flow['end_time'] = timestamp
                    flow['total_packets'] += 1
                    flow['total_bytes'] += packet_size
                    
                    # Extraire les drapeaux TCP
                    flags = self.extract_tcp_flags(packet)
                    for flag, value in flags.items():
                        flow['flags'][flag] += value
            
            # Convertir les flux en features pour le ML
            features_data = []
            for flow_id, flow_data in self.flows.items():
                features = self.extract_flow_features(flow_id, flow_data)
                if features:
                    features_data.append(features)
            
            # Créer DataFrame
            df = pd.DataFrame(features_data, columns=self.feature_columns)
            logger.info(f"Features extraites pour {len(df)} flux")
            
            return df
            
        except Exception as e:
            logger.error(f"Erreur lors de l'analyse PCAP: {e}")
            return pd.DataFrame()
    
    def extract_flow_features(self, flow_id, flow_data):
        """Extrait les features d'un flux pour le modèle ML"""
        try:
            start_time = flow_data['start_time']
            end_time = flow_data['end_time']
            duration = max(end_time - start_time, 0.000001)  # Éviter division par zéro
            
            # Calculer les features selon votre modèle
            horodatage = start_time
            port_destination = flow_data.get('dst_port', 0)
            protocole_ip = flow_data['protocol']
            durée_flux_sec = int(duration)
            nombre_paquets = flow_data['total_packets']
            nombre_octets = float(flow_data['total_bytes'])
            paquets_par_seconde = nombre_paquets / duration
            octets_par_seconde = nombre_octets / duration
            
            # Créer un hash simple pour la feature hash_1
            hash_input = f"{flow_id}_{horodatage}"
            hash_1 = float(int(hashlib.md5(hash_input.encode()).hexdigest()[:8], 16) % 5 - 2)
            
            return [
                horodatage, port_destination, protocole_ip, durée_flux_sec,
                nombre_paquets, nombre_octets, paquets_par_seconde,
                octets_par_seconde, hash_1
            ]
            
        except Exception as e:
            logger.error(f"Erreur extraction features pour flux {flow_id}: {e}")
            return None


class PcapHandler(FileSystemEventHandler):
    """Gestionnaire d'événements pour surveiller les nouveaux fichiers PCAP"""
    
    def __init__(self, output_dir, transfer_enabled=True):
        self.analyzer = PcapAnalyzer()
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.transfer_enabled = transfer_enabled
        
    def on_created(self, event):
        """Traite les nouveaux fichiers PCAP créés"""
        if event.is_dir:
            return
        
        if event.src_path.endswith('.pcap') or event.src_path.endswith('.pcapng'):
            # Attendre que le fichier soit complètement écrit
            time.sleep(2)
            self.process_pcap(event.src_path)
    
    def process_pcap(self, pcap_path):
        """Traite un fichier PCAP"""
        try:
            logger.info(f"Nouveau fichier PCAP détecté: {pcap_path}")
            
            # Analyser le PCAP
            df = self.analyzer.analyze_pcap(pcap_path)
            
            if not df.empty:
                # Générer nom de fichier CSV
                pcap_name = Path(pcap_path).stem
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                csv_filename = f"{pcap_name}_{timestamp}.csv"
                csv_path = self.output_dir / csv_filename
                
                # Sauvegarder en CSV
                df.to_csv(csv_path, index=False)
                logger.info(f"CSV sauvegardé: {csv_path}")
                
                # Transférer vers Windows si activé
                if self.transfer_enabled:
                    self.transfer_to_windows(csv_path)
                
                # Créer fichier de métadonnées
                self.create_metadata(csv_path, pcap_path, len(df))
                
            else:
                logger.warning(f"Aucune donnée extraite de {pcap_path}")
                
        except Exception as e:
            logger.error(f"Erreur traitement PCAP {pcap_path}: {e}")
    
    def transfer_to_windows(self, csv_path):
        """Transfère le fichier CSV vers la machine Windows"""
        try:
            # Configuration à adapter selon votre réseau
            windows_host = "192.168.1.100"  # IP de votre machine Windows
            windows_user = "Sanou"
            windows_path = "/cygdrive/c/Users/Sanou/Documents/MEMOIRE_M2/données/incoming/"
            
            # Utiliser SCP pour transférer
            scp_cmd = [
                "scp",
                str(csv_path),
                f"{windows_user}@{windows_host}:{windows_path}"
            ]
            
            result = subprocess.run(scp_cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                logger.info(f"Fichier transféré avec succès: {csv_path.name}")
            else:
                logger.error(f"Erreur transfert SCP: {result.stderr}")
                
        except Exception as e:
            logger.error(f"Erreur transfert vers Windows: {e}")
    
    def create_metadata(self, csv_path, pcap_path, num_flows):
        """Crée un fichier de métadonnées"""
        metadata = {
            "csv_file": str(csv_path),
            "source_pcap": str(pcap_path),
            "timestamp": datetime.now().isoformat(),
            "num_flows": num_flows,
            "status": "ready_for_classification"
        }
        
        metadata_path = csv_path.with_suffix('.json')
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)


def main():
    parser = argparse.ArgumentParser(description='Convertisseur PCAP vers CSV pour détection DDoS')
    parser.add_argument('--input-dir', required=True, help='Dossier à surveiller pour les fichiers PCAP')
    parser.add_argument('--output-dir', required=True, help='Dossier de sortie pour les fichiers CSV')
    parser.add_argument('--no-transfer', action='store_true', help='Désactiver le transfert automatique')
    parser.add_argument('--single-file', help='Traiter un seul fichier PCAP (mode batch)')
    
    args = parser.parse_args()
    
    # Mode single file
    if args.single_file:
        handler = PcapHandler(args.output_dir, transfer_enabled=not args.no_transfer)
        handler.process_pcap(args.single_file)
        return
    
    # Mode surveillance continue
    logger.info("Démarrage du convertisseur PCAP vers CSV")
    logger.info(f"Surveillance du dossier: {args.input_dir}")
    logger.info(f"Sortie CSV: {args.output_dir}")
    
    event_handler = PcapHandler(args.output_dir, transfer_enabled=not args.no_transfer)
    observer = Observer()
    observer.schedule(event_handler, args.input_dir, recursive=False)
    
    try:
        observer.start()
        logger.info("Surveillance activée. Appuyez sur Ctrl+C pour arrêter.")
        
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        logger.info("Arrêt demandé par l'utilisateur")
        observer.stop()
    
    observer.join()
    logger.info("Convertisseur arrêté")


if __name__ == "__main__":
    main()