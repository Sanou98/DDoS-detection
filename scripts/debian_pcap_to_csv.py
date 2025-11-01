#!/usr/bin/env python3
"""
Script de conversion PCAP vers CSV pour Debian (Superviseur)
Convertit automatiquement les captures Wireshark en format CSV pour le modèle ML

Installation requise sur Debian:
    sudo apt install tshark python3-pandas python3-scapy
    pip3 install pyshark pandas
"""

import os
import sys
import time
import hashlib
import pandas as pd
from pathlib import Path
from datetime import datetime
import logging
import subprocess
import json

# Configuration logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class PcapToCSVConverter:
    """Convertisseur PCAP vers CSV pour le modèle DDoS"""
    
    def __init__(self, input_dir="/home/sanou/captures", output_dir="/home/sanou/csv_output"):
        self.input_dir = Path(input_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True, parents=True)
        
        # Colonnes attendues par le modèle ML
        self.target_columns = [
            'horodatage', 'port_destination', 'protocole_ip', 'durée_flux_sec',
            'nombre_paquets', 'nombre_octets', 'paquets_par_seconde',
            'octets_par_seconde', 'hash_1', 'label'
        ]
        
        self.processed_files = set()
        
    def convert_pcap_to_csv_tshark(self, pcap_file):
        """Convertit un fichier PCAP en CSV en utilisant tshark"""
        try:
            logger.info(f"Conversion de {pcap_file.name} avec tshark...")
            
            # Utiliser tshark pour extraire les données
            cmd = [
                'tshark',
                '-r', str(pcap_file),
                '-T', 'fields',
                '-e', 'frame.time_epoch',      # Horodatage
                '-e', 'ip.src',                # IP source
                '-e', 'ip.dst',                # IP destination
                '-e', 'tcp.srcport',           # Port source TCP
                '-e', 'tcp.dstport',           # Port destination TCP
                '-e', 'udp.srcport',           # Port source UDP
                '-e', 'udp.dstport',           # Port destination UDP
                '-e', 'ip.proto',              # Protocole IP
                '-e', 'frame.len',             # Taille du paquet
                '-e', 'tcp.flags',             # Flags TCP
                '-E', 'header=y',
                '-E', 'separator=,',
                '-E', 'quote=d',
                '-E', 'occurrence=f'
            ]
            
            # Exécuter tshark
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300  # 5 minutes max
            )
            
            if result.returncode != 0:
                logger.error(f"Erreur tshark: {result.stderr}")
                return None
            
            # Sauvegarder temporairement
            temp_csv = self.output_dir / f"temp_{pcap_file.stem}.csv"
            with open(temp_csv, 'w') as f:
                f.write(result.stdout)
            
            return temp_csv
            
        except subprocess.TimeoutExpired:
            logger.error(f"Timeout lors de la conversion de {pcap_file.name}")
            return None
        except Exception as e:
            logger.error(f"Erreur conversion {pcap_file.name}: {e}")
            return None
    
    def process_csv_for_ml(self, temp_csv, original_pcap):
        """Transforme le CSV brut en format attendu par le modèle ML"""
        try:
            # Lire le CSV brut de tshark
            df_raw = pd.read_csv(temp_csv)
            
            if df_raw.empty:
                logger.warning(f"Fichier CSV vide: {temp_csv}")
                return None
            
            logger.info(f"Traitement de {len(df_raw)} paquets")
            
            # Créer le dataframe pour le modèle
            df_processed = pd.DataFrame()
            
            # 1. Horodatage
            df_processed['horodatage'] = pd.to_numeric(
                df_raw['frame.time_epoch'], errors='coerce'
            ).fillna(0)
            
            # 2. Port destination (TCP ou UDP)
            df_processed['port_destination'] = df_raw['tcp.dstport'].fillna(
                df_raw['udp.dstport']
            ).fillna(0).astype(int)
            
            # 3. Protocole IP (6=TCP, 17=UDP, 1=ICMP, etc.)
            df_processed['protocole_ip'] = pd.to_numeric(
                df_raw['ip.proto'], errors='coerce'
            ).fillna(0).astype(int)
            
            # 4. Taille des paquets (frame.len)
            df_processed['nombre_octets'] = pd.to_numeric(
                df_raw['frame.len'], errors='coerce'
            ).fillna(0).astype(int)
            
            # Agréger par flux (même IP src/dst et ports)
            # Pour simplifier, on groupe par plages de temps de 1 seconde
            df_processed['time_window'] = (df_processed['horodatage'] // 1).astype(int)
            
            # Grouper par fenêtre temporelle
            flows = df_processed.groupby('time_window').agg({
                'horodatage': 'first',
                'port_destination': 'first',
                'protocole_ip': 'first',
                'nombre_octets': 'sum'
            }).reset_index(drop=True)
            
            # Calculer le nombre de paquets par fenêtre
            packet_counts = df_processed.groupby('time_window').size().reset_index(name='nombre_paquets')
            flows['nombre_paquets'] = packet_counts['nombre_paquets']
            
            # 5. Durée du flux (on suppose 1 seconde par fenêtre pour simplifier)
            flows['durée_flux_sec'] = 1.0
            
            # 6. Paquets par seconde
            flows['paquets_par_seconde'] = flows['nombre_paquets'] / flows['durée_flux_sec']
            
            # 7. Octets par seconde
            flows['octets_par_seconde'] = flows['nombre_octets'] / flows['durée_flux_sec']
            
            # 8. Hash (pour l'unicité du flux)
            flows['hash_1'] = flows.apply(
                lambda row: int(hashlib.md5(
                    f"{row['horodatage']}{row['port_destination']}{row['protocole_ip']}".encode()
                ).hexdigest()[:8], 16),
                axis=1
            )
            
            # 9. Label (0 = normal, 1 = attaque)
            # Pour l'instant, on met 1 (attaque détectée par seuil)
            # Seuil simple: si plus de 100 paquets/sec ou plus de 64000 octets/sec
            flows['label'] = (
                (flows['paquets_par_seconde'] > 100) | 
                (flows['octets_par_seconde'] > 64000)
            ).astype(int)
            
            # S'assurer que toutes les colonnes sont présentes
            for col in self.target_columns:
                if col not in flows.columns:
                    flows[col] = 0
            
            # Sélectionner uniquement les colonnes attendues
            df_final = flows[self.target_columns]
            
            # Sauvegarder le CSV final
            output_csv = self.output_dir / f"{original_pcap.stem}_processed.csv"
            df_final.to_csv(output_csv, index=False)
            
            logger.info(f"✅ CSV créé: {output_csv} ({len(df_final)} flux)")
            
            # Nettoyer le fichier temporaire
            temp_csv.unlink()
            
            return output_csv
            
        except Exception as e:
            logger.error(f"Erreur traitement CSV: {e}")
            return None
    
    def convert_pcap(self, pcap_file):
        """Convertit un fichier PCAP complet en CSV pour le ML"""
        try:
            # Éviter le retraitement
            file_key = f"{pcap_file.name}_{pcap_file.stat().st_mtime}"
            if file_key in self.processed_files:
                logger.info(f"Fichier déjà traité: {pcap_file.name}")
                return None
            
            # Étape 1: Conversion PCAP -> CSV brut avec tshark
            temp_csv = self.convert_pcap_to_csv_tshark(pcap_file)
            if not temp_csv:
                return None
            
            # Étape 2: Transformation CSV brut -> CSV pour ML
            output_csv = self.process_csv_for_ml(temp_csv, pcap_file)
            
            if output_csv:
                self.processed_files.add(file_key)
                
                # Créer un fichier de métadonnées
                meta_file = output_csv.with_suffix('.json')
                metadata = {
                    'source_pcap': str(pcap_file),
                    'processed_at': datetime.now().isoformat(),
                    'converter_version': '1.0.0'
                }
                with open(meta_file, 'w') as f:
                    json.dump(metadata, f, indent=2)
            
            return output_csv
            
        except Exception as e:
            logger.error(f"Erreur conversion complète {pcap_file}: {e}")
            return None
    
    def watch_directory(self):
        """Surveille le répertoire d'entrée pour de nouveaux fichiers PCAP"""
        logger.info(f"📂 Surveillance du répertoire: {self.input_dir}")
        logger.info(f"📁 Sortie CSV dans: {self.output_dir}")
        
        processed_count = 0
        
        try:
            while True:
                # Lister tous les fichiers PCAP
                pcap_files = list(self.input_dir.glob("*.pcap")) + \
                            list(self.input_dir.glob("*.pcapng"))
                
                for pcap_file in pcap_files:
                    output_csv = self.convert_pcap(pcap_file)
                    if output_csv:
                        processed_count += 1
                        logger.info(f"✅ Total traité: {processed_count} fichiers")
                
                # Attendre avant la prochaine vérification
                time.sleep(5)
                
        except KeyboardInterrupt:
            logger.info(f"\n⏹️  Arrêt de la surveillance. Total traité: {processed_count}")

def main():
    """Point d'entrée principal"""
    print("╔═══════════════════════════════════════════════════════════╗")
    print("║  📊 Convertisseur PCAP → CSV pour Détection DDoS        ║")
    print("║  Debian Superviseur (192.168.1.30)                       ║")
    print("╚═══════════════════════════════════════════════════════════╝")
    print()
    
    # Vérifier que tshark est installé
    try:
        subprocess.run(['tshark', '--version'], capture_output=True, check=True)
        logger.info("✅ tshark détecté")
    except (subprocess.CalledProcessError, FileNotFoundError):
        logger.error("❌ tshark non installé. Installez avec: sudo apt install tshark")
        sys.exit(1)
    
    # Créer le convertisseur
    converter = PcapToCSVConverter(
        input_dir="/home/sanou/captures",
        output_dir="/home/sanou/csv_output"
    )
    
    # Démarrer la surveillance
    converter.watch_directory()

if __name__ == "__main__":
    main()
