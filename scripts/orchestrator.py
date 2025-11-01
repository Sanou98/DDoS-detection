#!/usr/bin/env python3
"""
Orchestrateur principal du système de détection DDoS
Automatise tout le processus depuis la capture jusqu'à l'affichage

Flux automatisé:
1. Kali: Lance des attaques DDoS
2. Debian: Capture le trafic avec Wireshark/tcpdump
3. Debian: Convertit PCAP vers CSV 
4. Debian: Transfère les données vers Windows
5. Windows: Classification ML
6. Dashboard: Affichage en temps réel

Ce script peut être exécuté sur Windows pour coordonner toutes les machines.
"""

import subprocess
import time
import logging
import json
import threading
from pathlib import Path
import argparse
import paramiko
import os
import sys
from datetime import datetime
import schedule

# Configuration logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - [%(name)s] %(message)s',
    handlers=[
        logging.FileHandler('orchestrator.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class NetworkConfig:
    """Configuration réseau des VMs"""
    
    def __init__(self):
        # Adresses IP des VMs (à adapter selon votre réseau)
        self.KALI_IP = "192.168.1.101"
        self.UBUNTU_IP = "192.168.1.102" 
        self.DEBIAN_IP = "192.168.1.103"
        self.WINDOWS_IP = "192.168.1.100"
        
        # Identifiants SSH (à adapter)
        self.SSH_USER = "user"
        self.SSH_PASSWORD = "password"  # Ou utiliser des clés SSH
        
        # Ports et services
        self.DASHBOARD_PORT = 3000
        self.API_PORT = 5000

class VMController:
    """Contrôleur pour gérer les VMs via SSH"""
    
    def __init__(self, config):
        self.config = config
        self.ssh_connections = {}
    
    def connect_ssh(self, ip, username=None, password=None):
        """Établit une connexion SSH"""
        try:
            ssh = paramiko.SSHClient()
            ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            
            username = username or self.config.SSH_USER
            password = password or self.config.SSH_PASSWORD
            
            ssh.connect(ip, username=username, password=password, timeout=10)
            self.ssh_connections[ip] = ssh
            logger.info(f"Connexion SSH établie avec {ip}")
            return ssh
            
        except Exception as e:
            logger.error(f"Échec connexion SSH {ip}: {e}")
            return None
    
    def execute_command(self, ip, command, background=False):
        """Exécute une commande sur une VM"""
        if ip not in self.ssh_connections:
            ssh = self.connect_ssh(ip)
            if not ssh:
                return None, f"Connexion SSH échouée pour {ip}"
        
        ssh = self.ssh_connections[ip]
        
        try:
            if background:
                command = f"nohup {command} &"
            
            stdin, stdout, stderr = ssh.exec_command(command)
            
            if not background:
                output = stdout.read().decode('utf-8')
                error = stderr.read().decode('utf-8')
                return_code = stdout.channel.recv_exit_status()
                
                if return_code == 0:
                    logger.info(f"Commande réussie sur {ip}: {command}")
                    return output, None
                else:
                    logger.error(f"Erreur sur {ip}: {error}")
                    return None, error
            else:
                logger.info(f"Commande lancée en arrière-plan sur {ip}: {command}")
                return "Background task started", None
                
        except Exception as e:
            logger.error(f"Erreur exécution commande {ip}: {e}")
            return None, str(e)
    
    def transfer_file(self, source_ip, source_path, dest_ip, dest_path):
        """Transfère un fichier entre deux VMs"""
        try:
            # Utiliser SCP via SSH
            command = f"scp {self.config.SSH_USER}@{source_ip}:{source_path} {dest_path}"
            result = subprocess.run(command, shell=True, capture_output=True, text=True)
            
            if result.returncode == 0:
                logger.info(f"Fichier transféré: {source_ip}:{source_path} -> {dest_ip}:{dest_path}")
                return True
            else:
                logger.error(f"Échec transfert: {result.stderr}")
                return False
                
        except Exception as e:
            logger.error(f"Erreur transfert fichier: {e}")
            return False
    
    def close_connections(self):
        """Ferme toutes les connexions SSH"""
        for ip, ssh in self.ssh_connections.items():
            try:
                ssh.close()
                logger.info(f"Connexion SSH fermée: {ip}")
            except:
                pass
        self.ssh_connections.clear()

class AttackScenario:
    """Scénarios d'attaque DDoS"""
    
    def __init__(self, vm_controller, config):
        self.vm = vm_controller
        self.config = config
    
    def syn_flood_attack(self, target_ip, target_port=80, duration=60):
        """Lance une attaque SYN flood"""
        command = f"""
        sudo hping3 -c 10000 -d 120 -S -w 64 -p {target_port} --flood --rand-source {target_ip}
        """
        logger.info(f"Lancement attaque SYN flood vers {target_ip}:{target_port}")
        return self.vm.execute_command(self.config.KALI_IP, command, background=True)
    
    def udp_flood_attack(self, target_ip, target_port=53, duration=60):
        """Lance une attaque UDP flood"""
        command = f"""
        sudo hping3 -2 -c 10000 -d 120 -p {target_port} --flood --rand-source {target_ip}
        """
        logger.info(f"Lancement attaque UDP flood vers {target_ip}:{target_port}")
        return self.vm.execute_command(self.config.KALI_IP, command, background=True)
    
    def icmp_flood_attack(self, target_ip, duration=60):
        """Lance une attaque ICMP flood"""
        command = f"""
        sudo hping3 -1 -c 10000 --flood --rand-source {target_ip}
        """
        logger.info(f"Lancement attaque ICMP flood vers {target_ip}")
        return self.vm.execute_command(self.config.KALI_IP, command, background=True)
    
    def mixed_attack(self, target_ip, duration=120):
        """Lance plusieurs types d'attaques simultanément"""
        logger.info(f"Lancement attaque mixte vers {target_ip}")
        
        # SYN flood sur port 80
        self.syn_flood_attack(target_ip, 80, duration//3)
        time.sleep(10)
        
        # UDP flood sur port 53
        self.udp_flood_attack(target_ip, 53, duration//3)
        time.sleep(10)
        
        # ICMP flood
        self.icmp_flood_attack(target_ip, duration//3)
    
    def stop_attacks(self):
        """Arrête toutes les attaques en cours"""
        commands = [
            "sudo pkill hping3",
            "sudo pkill nmap"
        ]
        
        for cmd in commands:
            self.vm.execute_command(self.config.KALI_IP, cmd)
        
        logger.info("Arrêt des attaques demandé")

class CaptureController:
    """Contrôleur de capture réseau sur Debian"""
    
    def __init__(self, vm_controller, config):
        self.vm = vm_controller
        self.config = config
        self.capture_active = False
    
    def start_capture(self, interface="eth0", duration=None):
        """Démarre la capture de paquets"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        capture_file = f"/tmp/capture_{timestamp}.pcap"
        
        if duration:
            command = f"sudo timeout {duration} tcpdump -i {interface} -w {capture_file}"
        else:
            command = f"sudo tcpdump -i {interface} -w {capture_file}"
        
        logger.info(f"Démarrage capture sur {interface} -> {capture_file}")
        
        result = self.vm.execute_command(self.config.DEBIAN_IP, command, background=True)
        if result[0]:
            self.capture_active = True
            return capture_file
        else:
            return None
    
    def stop_capture(self):
        """Arrête la capture de paquets"""
        commands = [
            "sudo pkill tcpdump",
            "sudo pkill wireshark"
        ]
        
        for cmd in commands:
            self.vm.execute_command(self.config.DEBIAN_IP, cmd)
        
        self.capture_active = False
        logger.info("Capture arrêtée")
    
    def process_capture(self, pcap_file):
        """Lance le traitement du fichier PCAP"""
        script_path = "/opt/ddos-detection/pcap_to_csv_converter.py"
        output_dir = "/opt/ddos-detection/output"
        
        command = f"python3 {script_path} --single-file {pcap_file} --output-dir {output_dir}"
        
        logger.info(f"Traitement PCAP: {pcap_file}")
        return self.vm.execute_command(self.config.DEBIAN_IP, command)

class DashboardController:
    """Contrôleur du dashboard sur Windows"""
    
    def __init__(self, config):
        self.config = config
        self.api_process = None
        self.dashboard_process = None
    
    def start_api(self):
        """Démarre l'API backend"""
        try:
            api_path = Path(__file__).parent.parent / "api" / "ddos_api.py"
            
            self.api_process = subprocess.Popen([
                sys.executable, str(api_path)
            ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            
            logger.info("API backend démarrée")
            time.sleep(5)  # Attendre le démarrage
            return True
            
        except Exception as e:
            logger.error(f"Erreur démarrage API: {e}")
            return False
    
    def start_dashboard(self):
        """Démarre le dashboard React"""
        try:
            dashboard_dir = Path(__file__).parent.parent
            
            self.dashboard_process = subprocess.Popen([
                "npm", "run", "dev"
            ], cwd=str(dashboard_dir), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            
            logger.info("Dashboard React démarré")
            time.sleep(10)  # Attendre le démarrage
            return True
            
        except Exception as e:
            logger.error(f"Erreur démarrage dashboard: {e}")
            return False
    
    def stop_services(self):
        """Arrête les services"""
        if self.api_process:
            self.api_process.terminate()
            self.api_process = None
            
        if self.dashboard_process:
            self.dashboard_process.terminate()
            self.dashboard_process = None
            
        logger.info("Services Windows arrêtés")

class SystemOrchestrator:
    """Orchestrateur principal du système"""
    
    def __init__(self):
        self.config = NetworkConfig()
        self.vm_controller = VMController(self.config)
        self.attack_scenario = AttackScenario(self.vm_controller, self.config)
        self.capture_controller = CaptureController(self.vm_controller, self.config)
        self.dashboard_controller = DashboardController(self.config)
        
        self.running = False
    
    def setup_system(self):
        """Initialise le système"""
        logger.info("=== Initialisation du système de détection DDoS ===")
        
        # 1. Vérifier la connectivité des VMs
        logger.info("Vérification connectivité VMs...")
        vms = [
            (self.config.KALI_IP, "Kali Linux"),
            (self.config.UBUNTU_IP, "Ubuntu Target"),
            (self.config.DEBIAN_IP, "Debian Supervisor")
        ]
        
        for ip, name in vms:
            if not self.vm_controller.connect_ssh(ip):
                logger.error(f"Impossible de se connecter à {name} ({ip})")
                return False
        
        # 2. Démarrer les services Windows
        logger.info("Démarrage services Windows...")
        if not self.dashboard_controller.start_api():
            logger.error("Échec démarrage API")
            return False
            
        if not self.dashboard_controller.start_dashboard():
            logger.error("Échec démarrage dashboard")
            return False
        
        # 3. Préparer les scripts sur les VMs
        self.deploy_scripts()
        
        logger.info("=== Système initialisé avec succès ===")
        return True
    
    def deploy_scripts(self):
        """Déploie les scripts sur les VMs"""
        logger.info("Déploiement des scripts...")
        
        # Créer les répertoires nécessaires
        commands = [
            (self.config.DEBIAN_IP, "sudo mkdir -p /opt/ddos-detection/output"),
            (self.config.DEBIAN_IP, "sudo chmod 777 /opt/ddos-detection/output"),
            (self.config.UBUNTU_IP, "sudo mkdir -p /var/log/ddos-target")
        ]
        
        for ip, cmd in commands:
            self.vm_controller.execute_command(ip, cmd)
        
        # Note: Les scripts devront être transférés manuellement ou via un mécanisme de déploiement
        logger.info("Scripts déployés")
    
    def run_detection_cycle(self, attack_type="syn_flood", duration=300):
        """Lance un cycle complet de détection"""
        logger.info(f"=== Cycle de détection: {attack_type} ({duration}s) ===")
        
        try:
            # 1. Démarrer la capture
            logger.info("1. Démarrage capture réseau...")
            capture_file = self.capture_controller.start_capture(duration=duration)
            if not capture_file:
                logger.error("Échec démarrage capture")
                return False
            
            time.sleep(5)  # Laisser la capture se stabiliser
            
            # 2. Lancer l'attaque
            logger.info(f"2. Lancement attaque {attack_type}...")
            if attack_type == "syn_flood":
                self.attack_scenario.syn_flood_attack(self.config.UBUNTU_IP, duration=duration-60)
            elif attack_type == "udp_flood":
                self.attack_scenario.udp_flood_attack(self.config.UBUNTU_IP, duration=duration-60)
            elif attack_type == "icmp_flood":
                self.attack_scenario.icmp_flood_attack(self.config.UBUNTU_IP, duration=duration-60)
            elif attack_type == "mixed":
                self.attack_scenario.mixed_attack(self.config.UBUNTU_IP, duration=duration-60)
            
            # 3. Attendre la fin
            logger.info("3. Attente fin d'attaque...")
            time.sleep(duration - 30)
            
            # 4. Arrêter l'attaque et la capture
            logger.info("4. Arrêt attaque et capture...")
            self.attack_scenario.stop_attacks()
            self.capture_controller.stop_capture()
            
            time.sleep(10)  # Laisser les processus se terminer
            
            # 5. Traiter la capture
            logger.info("5. Traitement des données capturées...")
            self.capture_controller.process_capture(capture_file)
            
            logger.info("=== Cycle terminé avec succès ===")
            return True
            
        except Exception as e:
            logger.error(f"Erreur pendant le cycle: {e}")
            self.emergency_stop()
            return False
    
    def run_continuous_mode(self, interval_minutes=15):
        """Mode de fonctionnement continu"""
        logger.info(f"=== Mode continu démarré (intervalle: {interval_minutes} min) ===")
        
        attack_types = ["syn_flood", "udp_flood", "icmp_flood", "mixed"]
        attack_index = 0
        
        self.running = True
        
        while self.running:
            try:
                # Sélectionner le type d'attaque
                attack_type = attack_types[attack_index % len(attack_types)]
                attack_index += 1
                
                # Lancer le cycle
                success = self.run_detection_cycle(attack_type, duration=interval_minutes * 60 - 60)
                
                if not success:
                    logger.error("Cycle échoué - pause de 5 minutes")
                    time.sleep(300)
                else:
                    # Pause entre les cycles
                    logger.info(f"Pause de {interval_minutes} minutes avant le prochain cycle...")
                    time.sleep(60)  # 1 minute de pause
                
            except KeyboardInterrupt:
                logger.info("Arrêt demandé par l'utilisateur")
                self.running = False
            except Exception as e:
                logger.error(f"Erreur en mode continu: {e}")
                time.sleep(300)  # Pause de 5 minutes en cas d'erreur
    
    def emergency_stop(self):
        """Arrêt d'urgence du système"""
        logger.warning("=== ARRÊT D'URGENCE ===")
        
        self.attack_scenario.stop_attacks()
        self.capture_controller.stop_capture()
        self.dashboard_controller.stop_services()
        self.vm_controller.close_connections()
        
        self.running = False
        logger.info("Arrêt d'urgence terminé")
    
    def cleanup(self):
        """Nettoyage des ressources"""
        logger.info("Nettoyage des ressources...")
        
        self.dashboard_controller.stop_services()
        self.vm_controller.close_connections()
        
        logger.info("Nettoyage terminé")

def main():
    parser = argparse.ArgumentParser(description='Orchestrateur système DDoS Detection')
    parser.add_argument('--setup', action='store_true', help='Initialiser le système')
    parser.add_argument('--single-cycle', choices=['syn_flood', 'udp_flood', 'icmp_flood', 'mixed'], 
                       help='Lancer un seul cycle d\'attaque')
    parser.add_argument('--continuous', type=int, default=15, 
                       help='Mode continu (intervalle en minutes)')
    parser.add_argument('--duration', type=int, default=300, 
                       help='Durée d\'un cycle en secondes')
    
    args = parser.parse_args()
    
    orchestrator = SystemOrchestrator()
    
    try:
        if args.setup:
            success = orchestrator.setup_system()
            if success:
                logger.info("Système prêt. Utilisez --single-cycle ou --continuous pour commencer.")
            else:
                logger.error("Échec de l'initialisation")
                return 1
        
        elif args.single_cycle:
            if not orchestrator.setup_system():
                return 1
            success = orchestrator.run_detection_cycle(args.single_cycle, args.duration)
            return 0 if success else 1
        
        elif args.continuous:
            if not orchestrator.setup_system():
                return 1
            orchestrator.run_continuous_mode(args.continuous)
        
        else:
            parser.print_help()
            
    except KeyboardInterrupt:
        logger.info("Interruption par l'utilisateur")
        orchestrator.emergency_stop()
    except Exception as e:
        logger.error(f"Erreur fatale: {e}")
        orchestrator.emergency_stop()
        return 1
    finally:
        orchestrator.cleanup()
    
    return 0

if __name__ == "__main__":
    exit(main())