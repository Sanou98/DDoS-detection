#!/usr/bin/env python3
"""
Système de transfert de données depuis Debian vers Windows
Supporte SCP, SFTP, HTTP API et montage réseau
"""

import os
import sys
import time
import json
import requests
import paramiko
import subprocess
import threading
import argparse
from datetime import datetime
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import schedule

class DataTransferHandler:
    def __init__(self, config_file="transfer_config.json"):
        self.config = self.load_config(config_file)
        self.stats = {
            'files_transferred': 0,
            'bytes_transferred': 0,
            'failed_transfers': 0,
            'start_time': datetime.now()
        }
        self.running = False
        
    def load_config(self, config_file):
        """Charge la configuration depuis un fichier JSON"""
        default_config = {
            'windows_host': '192.168.1.100',
            'windows_user': 'Sanou',
            'windows_password': '',  # À configurer
            'source_directory': '/opt/ddos-detection/output',
            'destination_directory': 'C:/Users/Sanou/Documents/MEMOIRE_M2/données/incoming',
            'transfer_methods': ['scp', 'api', 'smb'],
            'api_endpoint': 'http://192.168.1.100:5000/api/upload',
            'file_patterns': ['*.csv', '*.json', '*.pcap'],
            'archive_after_transfer': True,
            'retry_attempts': 3,
            'batch_size': 10
        }
        
        try:
            if os.path.exists(config_file):
                with open(config_file, 'r') as f:
                    config = json.load(f)
                # Fusionner avec les valeurs par défaut
                for key, value in default_config.items():
                    if key not in config:
                        config[key] = value
                return config
            else:
                # Créer fichier de config par défaut
                with open(config_file, 'w') as f:
                    json.dump(default_config, f, indent=2)
                print(f"[CONFIG] Fichier de configuration créé: {config_file}")
                print("[CONFIG] Veuillez configurer les paramètres avant de continuer")
                return default_config
        except Exception as e:
            print(f"[CONFIG ERROR] Erreur lecture configuration: {e}")
            return default_config
    
    def transfer_via_scp(self, local_file, remote_path):
        """Transfert via SCP"""
        try:
            cmd = [
                'scp', 
                '-o', 'StrictHostKeyChecking=no',
                '-o', 'UserKnownHostsFile=/dev/null',
                local_file,
                f"{self.config['windows_user']}@{self.config['windows_host']}:{remote_path}"
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            
            if result.returncode == 0:
                return True, "Succès"
            else:
                return False, f"Erreur SCP: {result.stderr}"
                
        except subprocess.TimeoutExpired:
            return False, "Timeout SCP"
        except Exception as e:
            return False, f"Exception SCP: {str(e)}"
    
    def transfer_via_sftp(self, local_file, remote_path):
        """Transfert via SFTP"""
        try:
            ssh = paramiko.SSHClient()
            ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            
            ssh.connect(
                hostname=self.config['windows_host'],
                username=self.config['windows_user'],
                password=self.config['windows_password'],
                timeout=30
            )
            
            sftp = ssh.open_sftp()
            
            # Créer le répertoire distant si nécessaire
            try:
                sftp.makedirs(os.path.dirname(remote_path))
            except:
                pass
            
            sftp.put(local_file, remote_path)
            
            sftp.close()
            ssh.close()
            
            return True, "Succès SFTP"
            
        except Exception as e:
            return False, f"Erreur SFTP: {str(e)}"
    
    def transfer_via_api(self, local_file, metadata=None):
        """Transfert via API REST"""
        try:
            with open(local_file, 'rb') as f:
                files = {'file': f}
                data = {
                    'filename': os.path.basename(local_file),
                    'timestamp': datetime.now().isoformat(),
                    'metadata': json.dumps(metadata) if metadata else '{}'
                }
                
                response = requests.post(
                    self.config['api_endpoint'],
                    files=files,
                    data=data,
                    timeout=60
                )
                
                if response.status_code == 200:
                    return True, "Succès API"
                else:
                    return False, f"Erreur API: {response.status_code} - {response.text}"
                    
        except requests.exceptions.Timeout:
            return False, "Timeout API"
        except Exception as e:
            return False, f"Exception API: {str(e)}"
    
    def transfer_via_smb(self, local_file, remote_path):
        """Transfert via montage SMB/CIFS"""
        try:
            # Monter le partage si pas déjà fait
            mount_point = "/tmp/windows_share"
            os.makedirs(mount_point, exist_ok=True)
            
            # Vérifier si déjà monté
            mount_check = subprocess.run(['mountpoint', mount_point], 
                                       capture_output=True)
            
            if mount_check.returncode != 0:
                # Monter le partage
                mount_cmd = [
                    'sudo', 'mount', '-t', 'cifs',
                    f"//{self.config['windows_host']}/Users",
                    mount_point,
                    '-o', f"username={self.config['windows_user']},password={self.config['windows_password']}"
                ]
                
                result = subprocess.run(mount_cmd, capture_output=True, text=True)
                if result.returncode != 0:
                    return False, f"Erreur montage SMB: {result.stderr}"
            
            # Copier le fichier
            dest_path = os.path.join(mount_point, 
                                   self.config['destination_directory'].replace('C:/', ''),
                                   os.path.basename(local_file))
            
            os.makedirs(os.path.dirname(dest_path), exist_ok=True)
            
            result = subprocess.run(['cp', local_file, dest_path], 
                                  capture_output=True, text=True)
            
            if result.returncode == 0:
                return True, "Succès SMB"
            else:
                return False, f"Erreur copie SMB: {result.stderr}"
                
        except Exception as e:
            return False, f"Exception SMB: {str(e)}"
    
    def transfer_file(self, local_file, metadata=None):
        """Tente de transférer un fichier avec plusieurs méthodes"""
        print(f"[TRANSFER] Début transfert: {os.path.basename(local_file)}")
        
        remote_filename = os.path.basename(local_file)
        remote_path = os.path.join(self.config['destination_directory'], remote_filename)
        
        # Essayer chaque méthode de transfert
        for method in self.config['transfer_methods']:
            for attempt in range(self.config['retry_attempts']):
                try:
                    if method == 'scp':
                        success, message = self.transfer_via_scp(local_file, remote_path)
                    elif method == 'sftp':
                        success, message = self.transfer_via_sftp(local_file, remote_path)
                    elif method == 'api':
                        success, message = self.transfer_via_api(local_file, metadata)
                    elif method == 'smb':
                        success, message = self.transfer_via_smb(local_file, remote_path)
                    else:
                        continue
                    
                    if success:
                        print(f"[TRANSFER] ✓ {remote_filename} via {method.upper()}")
                        self.stats['files_transferred'] += 1
                        self.stats['bytes_transferred'] += os.path.getsize(local_file)
                        
                        # Archiver le fichier si configuré
                        if self.config['archive_after_transfer']:
                            self.archive_file(local_file)
                        
                        return True
                    else:
                        print(f"[TRANSFER] ✗ {method.upper()} tentative {attempt + 1}: {message}")
                        
                except Exception as e:
                    print(f"[TRANSFER] ✗ Erreur {method.upper()}: {str(e)}")
                
                if attempt < self.config['retry_attempts'] - 1:
                    time.sleep(2 ** attempt)  # Backoff exponentiel
        
        # Échec de tous les transferts
        print(f"[TRANSFER] ✗ ÉCHEC transfert: {remote_filename}")
        self.stats['failed_transfers'] += 1
        return False
    
    def archive_file(self, file_path):
        """Archive un fichier transféré"""
        try:
            archive_dir = os.path.join(os.path.dirname(file_path), 'transferred')
            os.makedirs(archive_dir, exist_ok=True)
            
            archive_path = os.path.join(archive_dir, os.path.basename(file_path))
            os.rename(file_path, archive_path)
            
        except Exception as e:
            print(f"[ARCHIVE ERROR] {str(e)}")
    
    def scan_and_transfer_files(self):
        """Scanne le répertoire source et transfère les nouveaux fichiers"""
        source_dir = self.config['source_directory']
        
        if not os.path.exists(source_dir):
            print(f"[ERROR] Répertoire source introuvable: {source_dir}")
            return
        
        # Rechercher fichiers correspondant aux patterns
        files_to_transfer = []
        
        for pattern in self.config['file_patterns']:
            import glob
            pattern_path = os.path.join(source_dir, pattern)
            files_to_transfer.extend(glob.glob(pattern_path))
        
        # Filtrer les fichiers récents (modifiés dans les dernières 5 minutes)
        recent_files = []
        current_time = time.time()
        
        for file_path in files_to_transfer:
            if os.path.isfile(file_path):
                modification_time = os.path.getmtime(file_path)
                if current_time - modification_time < 300:  # 5 minutes
                    recent_files.append(file_path)
        
        if not recent_files:
            return
        
        print(f"[SCAN] {len(recent_files)} fichiers trouvés pour transfert")
        
        # Traitement par batch
        batch_size = self.config['batch_size']
        for i in range(0, len(recent_files), batch_size):
            batch = recent_files[i:i + batch_size]
            
            for file_path in batch:
                if not self.running:
                    break
                    
                # Métadonnées du fichier
                metadata = {
                    'source_path': file_path,
                    'size_bytes': os.path.getsize(file_path),
                    'modification_time': os.path.getmtime(file_path),
                    'transfer_time': time.time()
                }
                
                self.transfer_file(file_path, metadata)
                
            # Pause entre les batches
            if i + batch_size < len(recent_files):
                time.sleep(1)
    
    def continuous_monitoring(self, interval=30):
        """Surveillance continue avec transfert automatique"""
        print(f"[MONITOR] Démarrage surveillance continue (intervalle: {interval}s)")
        
        while self.running:
            try:
                self.scan_and_transfer_files()
                time.sleep(interval)
                
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"[MONITOR ERROR] {str(e)}")
                time.sleep(interval)
    
    def start_file_watcher(self):
        """Démarre la surveillance en temps réel des fichiers"""
        
        class TransferHandler(FileSystemEventHandler):
            def __init__(self, transfer_system):
                self.transfer_system = transfer_system
                
            def on_created(self, event):
                if event.is_directory:
                    return
                    
                file_path = event.src_path
                
                # Vérifier si le fichier correspond aux patterns
                for pattern in self.transfer_system.config['file_patterns']:
                    import fnmatch
                    if fnmatch.fnmatch(os.path.basename(file_path), pattern):
                        # Attendre que le fichier soit complètement écrit
                        time.sleep(2)
                        
                        if os.path.exists(file_path):
                            metadata = {
                                'source_path': file_path,
                                'size_bytes': os.path.getsize(file_path),
                                'creation_time': time.time()
                            }
                            self.transfer_system.transfer_file(file_path, metadata)
                        break
        
        observer = Observer()
        event_handler = TransferHandler(self)
        observer.schedule(event_handler, self.config['source_directory'], recursive=True)
        
        print(f"[WATCHER] Surveillance temps réel: {self.config['source_directory']}")
        observer.start()
        
        try:
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            pass
        finally:
            observer.stop()
            observer.join()
    
    def start_scheduled_transfers(self):
        """Démarre les transferts programmés"""
        # Transfert toutes les 5 minutes
        schedule.every(5).minutes.do(self.scan_and_transfer_files)
        
        # Transfert complet chaque heure
        schedule.every().hour.do(lambda: self.scan_and_transfer_files())
        
        print("[SCHEDULE] Transferts programmés configurés")
        print("  - Scan toutes les 5 minutes")
        print("  - Transfert complet chaque heure")
        
        while self.running:
            schedule.run_pending()
            time.sleep(1)
    
    def print_statistics(self):
        """Affiche les statistiques de transfert"""
        duration = datetime.now() - self.stats['start_time']
        
        print("\n" + "="*50)
        print("STATISTIQUES DE TRANSFERT")
        print("="*50)
        print(f"Durée de fonctionnement: {duration}")
        print(f"Fichiers transférés: {self.stats['files_transferred']}")
        print(f"Octets transférés: {self.stats['bytes_transferred']:,}")
        print(f"Transferts échoués: {self.stats['failed_transfers']}")
        
        if self.stats['files_transferred'] > 0:
            success_rate = (self.stats['files_transferred'] / 
                          (self.stats['files_transferred'] + self.stats['failed_transfers'])) * 100
            print(f"Taux de succès: {success_rate:.1f}%")
        
        print("="*50)

def main():
    parser = argparse.ArgumentParser(description="Système de transfert de données")
    parser.add_argument("--mode", required=True,
                      choices=['scan', 'monitor', 'watcher', 'scheduled'],
                      help="Mode de fonctionnement")
    parser.add_argument("--config", default="transfer_config.json",
                      help="Fichier de configuration")
    parser.add_argument("--interval", type=int, default=30,
                      help="Intervalle de surveillance (secondes)")
    parser.add_argument("--file", help="Transférer un fichier specific")
    
    args = parser.parse_args()
    
    transfer_system = DataTransferHandler(args.config)
    
    try:
        if args.file:
            # Transfert d'un fichier unique
            if os.path.exists(args.file):
                success = transfer_system.transfer_file(args.file)
                sys.exit(0 if success else 1)
            else:
                print(f"[ERROR] Fichier introuvable: {args.file}")
                sys.exit(1)
        
        transfer_system.running = True
        
        if args.mode == 'scan':
            # Scan unique
            transfer_system.scan_and_transfer_files()
            
        elif args.mode == 'monitor':
            # Surveillance continue
            transfer_system.continuous_monitoring(args.interval)
            
        elif args.mode == 'watcher':
            # Surveillance en temps réel
            transfer_system.start_file_watcher()
            
        elif args.mode == 'scheduled':
            # Transferts programmés
            transfer_system.start_scheduled_transfers()
    
    except KeyboardInterrupt:
        print("\n[INTERRUPT] Arrêt demandé")
        transfer_system.running = False
    
    except Exception as e:
        print(f"[ERROR] Erreur: {str(e)}")
        transfer_system.running = False
    
    finally:
        if transfer_system.running:
            transfer_system.running = False
        transfer_system.print_statistics()

if __name__ == "__main__":
    print("""
╔═══════════════════════════════════════════════════╗
║           Système de Transfert de Données         ║
║              Debian → Windows                     ║
╚═══════════════════════════════════════════════════╝
    """)
    
    main()