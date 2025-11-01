#!/usr/bin/env python3
"""
Scripts de surveillance et configuration pour Ubuntu (machine cible)
Surveille les performances et simule une charge normale
"""

import time
import threading
import subprocess
import psutil
import json
import os
import sys
from datetime import datetime
import argparse
import socket
import requests
import random

class TargetMonitor:
    def __init__(self, log_dir="/var/log/ddos-target"):
        self.log_dir = log_dir
        self.running = False
        self.monitoring_thread = None
        self.web_simulator_thread = None
        self.stats = {
            'start_time': None,
            'connections': 0,
            'requests': 0,
            'cpu_peak': 0,
            'memory_peak': 0,
            'alerts': []
        }
        
        # Créer le répertoire de logs
        os.makedirs(log_dir, exist_ok=True)
    
    def get_system_stats(self):
        """Récupérer les statistiques système"""
        return {
            'timestamp': datetime.now().isoformat(),
            'cpu_percent': psutil.cpu_percent(interval=1),
            'memory': psutil.virtual_memory()._asdict(),
            'disk': psutil.disk_usage('/')._asdict(),
            'network': psutil.net_io_counters()._asdict(),
            'connections': len(psutil.net_connections()),
            'load_avg': os.getloadavg() if hasattr(os, 'getloadavg') else [0, 0, 0]
        }
    
    def get_web_server_stats(self):
        """Statistiques spécifiques au serveur web Apache"""
        try:
            # Connexions HTTP actives
            connections = subprocess.run(
                ["netstat", "-an", "|", "grep", ":80", "|", "wc", "-l"],
                shell=True, capture_output=True, text=True
            )
            http_connections = int(connections.stdout.strip()) if connections.returncode == 0 else 0
            
            # Statut Apache (si mod_status activé)
            apache_stats = {}
            try:
                response = requests.get('http://localhost/server-status?auto', timeout=2)
                if response.status_code == 200:
                    for line in response.text.split('\n'):
                        if ':' in line:
                            key, value = line.split(':', 1)
                            apache_stats[key.strip()] = value.strip()
            except:
                pass
                
            return {
                'http_connections': http_connections,
                'apache_stats': apache_stats
            }
        except Exception as e:
            return {'error': str(e)}
    
    def monitor_system(self, interval=5):
        """Surveillance continue du système"""
        log_file = os.path.join(self.log_dir, f"monitor_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")
        
        print(f"[MONITOR] Démarrage surveillance système - Log: {log_file}")
        
        with open(log_file, 'w') as f:
            f.write("timestamp,cpu_percent,memory_used,memory_percent,disk_used,disk_percent,")
            f.write("network_sent,network_recv,connections,load_1m,load_5m,load_15m,")
            f.write("http_connections,alert_level\n")
            
            while self.running:
                try:
                    # Statistiques système
                    stats = self.get_system_stats()
                    web_stats = self.get_web_server_stats()
                    
                    # Détection d'anomalies
                    alert_level = self.detect_anomalies(stats, web_stats)
                    
                    # Écriture dans le log
                    log_line = f"{stats['timestamp']},{stats['cpu_percent']},{stats['memory']['used']},"
                    log_line += f"{stats['memory']['percent']},{stats['disk']['used']},{stats['disk']['percent']},"
                    log_line += f"{stats['network']['bytes_sent']},{stats['network']['bytes_recv']},"
                    log_line += f"{stats['connections']},{stats['load_avg'][0]},{stats['load_avg'][1]},"
                    log_line += f"{stats['load_avg'][2]},{web_stats.get('http_connections', 0)},{alert_level}\n"
                    
                    f.write(log_line)
                    f.flush()
                    
                    # Affichage console
                    if alert_level > 1:
                        print(f"[ALERT] CPU: {stats['cpu_percent']:.1f}% | "
                              f"RAM: {stats['memory']['percent']:.1f}% | "
                              f"Connexions: {stats['connections']} | "
                              f"HTTP: {web_stats.get('http_connections', 0)}")
                    
                    # Mise à jour statistiques
                    self.stats['cpu_peak'] = max(self.stats['cpu_peak'], stats['cpu_percent'])
                    self.stats['memory_peak'] = max(self.stats['memory_peak'], stats['memory']['percent'])
                    self.stats['connections'] = stats['connections']
                    
                    time.sleep(interval)
                    
                except Exception as e:
                    print(f"[MONITOR ERROR] {e}")
                    time.sleep(interval)
    
    def detect_anomalies(self, stats, web_stats):
        """Détecte les anomalies potentielles (attaque DDoS)"""
        alert_level = 0
        
        # Seuils d'alerte
        if stats['cpu_percent'] > 80:
            alert_level = max(alert_level, 2)
        elif stats['cpu_percent'] > 60:
            alert_level = max(alert_level, 1)
            
        if stats['memory']['percent'] > 85:
            alert_level = max(alert_level, 2)
        elif stats['memory']['percent'] > 70:
            alert_level = max(alert_level, 1)
            
        if stats['connections'] > 500:
            alert_level = max(alert_level, 3)
        elif stats['connections'] > 200:
            alert_level = max(alert_level, 2)
        elif stats['connections'] > 100:
            alert_level = max(alert_level, 1)
            
        if web_stats.get('http_connections', 0) > 300:
            alert_level = max(alert_level, 3)
            
        if stats['load_avg'][0] > 10:
            alert_level = max(alert_level, 3)
        elif stats['load_avg'][0] > 5:
            alert_level = max(alert_level, 2)
            
        # Enregistrer les alertes importantes
        if alert_level >= 2:
            alert = {
                'timestamp': stats['timestamp'],
                'level': alert_level,
                'cpu': stats['cpu_percent'],
                'memory': stats['memory']['percent'],
                'connections': stats['connections'],
                'load': stats['load_avg'][0]
            }
            self.stats['alerts'].append(alert)
            
        return alert_level
    
    def simulate_normal_traffic(self):
        """Simule du trafic normal pour créer une baseline"""
        print("[TRAFFIC SIM] Démarrage simulation trafic normal")
        
        urls = [
            'http://localhost/',
            'http://localhost/index.html',
            'http://localhost/about.html',
            'http://localhost/contact.html'
        ]
        
        while self.running:
            try:
                # Simulation de 1-5 requêtes par seconde
                for _ in range(random.randint(1, 5)):
                    if not self.running:
                        break
                        
                    url = random.choice(urls)
                    try:
                        response = requests.get(url, timeout=2)
                        self.stats['requests'] += 1
                    except:
                        pass
                    
                    time.sleep(random.uniform(0.1, 0.5))
                
                # Pause entre les rafales
                time.sleep(random.uniform(1, 3))
                
            except Exception as e:
                print(f"[TRAFFIC SIM ERROR] {e}")
                time.sleep(5)
    
    def setup_apache_monitoring(self):
        """Configure Apache pour le monitoring"""
        print("[SETUP] Configuration Apache pour monitoring")
        
        # Configuration mod_status
        status_config = """
<Location "/server-status">
    SetHandler server-status
    Require local
</Location>

<Location "/server-info">
    SetHandler server-info
    Require local
</Location>
"""
        
        try:
            # Activer mod_status
            subprocess.run(['sudo', 'a2enmod', 'status'], check=True)
            
            # Ajouter configuration
            with open('/tmp/status.conf', 'w') as f:
                f.write(status_config)
            
            subprocess.run(['sudo', 'cp', '/tmp/status.conf', '/etc/apache2/conf-available/'], check=True)
            subprocess.run(['sudo', 'a2enconf', 'status'], check=True)
            subprocess.run(['sudo', 'systemctl', 'reload', 'apache2'], check=True)
            
            print("[SETUP] Apache mod_status configuré")
            
        except Exception as e:
            print(f"[SETUP ERROR] Erreur configuration Apache: {e}")
    
    def configure_system_limits(self):
        """Configure les limites système pour résister aux attaques"""
        print("[SETUP] Configuration limites système")
        
        sysctl_config = """
# Protection contre les attaques DDoS
net.core.rmem_default = 262144
net.core.rmem_max = 16777216
net.core.wmem_default = 262144
net.core.wmem_max = 16777216
net.ipv4.tcp_rmem = 4096 65536 16777216
net.ipv4.tcp_wmem = 4096 65536 16777216
net.core.netdev_max_backlog = 5000
net.ipv4.tcp_no_metrics_save = 1
net.ipv4.tcp_syncookies = 1
net.ipv4.tcp_max_syn_backlog = 8192
net.ipv4.tcp_synack_retries = 2
net.ipv4.tcp_syn_retries = 5
net.ipv4.ip_local_port_range = 1024 65000
net.ipv4.tcp_fin_timeout = 15
net.ipv4.tcp_keepalive_time = 300
net.ipv4.tcp_tw_reuse = 1
"""
        
        try:
            with open('/tmp/ddos-protection.conf', 'w') as f:
                f.write(sysctl_config)
            
            subprocess.run(['sudo', 'cp', '/tmp/ddos-protection.conf', '/etc/sysctl.d/99-ddos-protection.conf'], check=True)
            subprocess.run(['sudo', 'sysctl', '-p', '/etc/sysctl.d/99-ddos-protection.conf'], check=True)
            
            print("[SETUP] Limites système configurées")
            
        except Exception as e:
            print(f"[SETUP ERROR] Erreur configuration système: {e}")
    
    def start_monitoring(self, simulate_traffic=True, monitor_interval=5):
        """Démarrer la surveillance"""
        if self.running:
            print("[ERROR] Surveillance déjà en cours")
            return
        
        self.running = True
        self.stats['start_time'] = datetime.now()
        
        # Thread de surveillance système
        self.monitoring_thread = threading.Thread(
            target=self.monitor_system, 
            args=(monitor_interval,)
        )
        self.monitoring_thread.start()
        
        # Thread de simulation de trafic
        if simulate_traffic:
            self.web_simulator_thread = threading.Thread(target=self.simulate_normal_traffic)
            self.web_simulator_thread.start()
    
    def stop_monitoring(self):
        """Arrêter la surveillance"""
        print("[STOP] Arrêt de la surveillance...")
        
        self.running = False
        
        if self.monitoring_thread and self.monitoring_thread.is_alive():
            self.monitoring_thread.join(timeout=5)
        
        if self.web_simulator_thread and self.web_simulator_thread.is_alive():
            self.web_simulator_thread.join(timeout=5)
        
        # Génération du rapport final
        self.generate_report()
    
    def generate_report(self):
        """Génère un rapport de l'attaque"""
        if not self.stats['start_time']:
            return
            
        duration = datetime.now() - self.stats['start_time']
        
        report = {
            'session_info': {
                'start_time': self.stats['start_time'].isoformat(),
                'end_time': datetime.now().isoformat(),
                'duration_seconds': duration.total_seconds()
            },
            'peak_values': {
                'cpu_peak': self.stats['cpu_peak'],
                'memory_peak': self.stats['memory_peak'],
                'max_connections': self.stats['connections']
            },
            'traffic_stats': {
                'total_requests': self.stats['requests']
            },
            'alerts': self.stats['alerts'][-50:],  # Dernières 50 alertes
            'alert_summary': {
                'total_alerts': len(self.stats['alerts']),
                'critical_alerts': len([a for a in self.stats['alerts'] if a['level'] >= 3]),
                'high_alerts': len([a for a in self.stats['alerts'] if a['level'] == 2])
            }
        }
        
        report_file = os.path.join(self.log_dir, f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
        
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"[REPORT] Rapport généré: {report_file}")
        print(f"[REPORT] Durée: {duration.total_seconds():.1f}s")
        print(f"[REPORT] CPU pic: {self.stats['cpu_peak']:.1f}%")
        print(f"[REPORT] RAM pic: {self.stats['memory_peak']:.1f}%")
        print(f"[REPORT] Alertes: {len(self.stats['alerts'])}")

def main():
    parser = argparse.ArgumentParser(description="Surveillance cible Ubuntu pour attaques DDoS")
    parser.add_argument("--action", required=True, 
                      choices=['setup', 'monitor', 'configure'],
                      help="Action à effectuer")
    parser.add_argument("--log-dir", default="/var/log/ddos-target", 
                      help="Répertoire des logs")
    parser.add_argument("--interval", type=int, default=5, 
                      help="Intervalle de surveillance (secondes)")
    parser.add_argument("--no-traffic", action='store_true',
                      help="Désactiver la simulation de trafic")
    parser.add_argument("--duration", type=int, default=0,
                      help="Durée de surveillance (0 = illimitée)")
    
    args = parser.parse_args()
    
    monitor = TargetMonitor(args.log_dir)
    
    try:
        if args.action == 'setup':
            print("=== Configuration Ubuntu Target ===")
            monitor.setup_apache_monitoring()
            monitor.configure_system_limits()
            print("[SETUP] Configuration terminée")
        
        elif args.action == 'configure':
            monitor.configure_system_limits()
        
        elif args.action == 'monitor':
            print("=== Démarrage surveillance DDoS ===")
            print("Appuyez sur Ctrl+C pour arrêter")
            
            monitor.start_monitoring(
                simulate_traffic=not args.no_traffic,
                monitor_interval=args.interval
            )
            
            if args.duration > 0:
                time.sleep(args.duration)
                monitor.stop_monitoring()
            else:
                # Surveillance continue
                try:
                    while True:
                        time.sleep(1)
                except KeyboardInterrupt:
                    pass
                finally:
                    monitor.stop_monitoring()
    
    except KeyboardInterrupt:
        print("\n[INTERRUPT] Arrêt demandé")
        if hasattr(monitor, 'running') and monitor.running:
            monitor.stop_monitoring()
    
    except Exception as e:
        print(f"[ERROR] Erreur: {e}")
        if hasattr(monitor, 'running') and monitor.running:
            monitor.stop_monitoring()

if __name__ == "__main__":
    print("""
╔═══════════════════════════════════════════════════╗
║            Ubuntu Target Monitoring               ║
║          Surveillance d'attaques DDoS             ║
╚═══════════════════════════════════════════════════╝
    """)
    
    main()