# Configuration VM Ubuntu (Cible) - Adresses IP Réelles

## Adresses IP du système
- **Ubuntu (Cible)**: 192.168.1.15
- **Debian (Superviseur)**: 192.168.223.134
- **Kali (Attaquant)**: 192.168.223.135
- **Windows (Dashboard)**: 192.168.1.8

## 1. Connexion SSH à Ubuntu
```bash
# Depuis votre machine hôte ou une autre VM
ssh ubuntu@192.168.1.15
```

## 2. Configuration réseau
```bash
# Transférer le script de configuration (depuis Debian)
scp sanou@192.168.223.134:~/network_config.sh ~/

# Ou créer le script directement
nano network_config.sh
# [Coller le contenu du script réseau mis à jour]

chmod +x network_config.sh
./network_config.sh ubuntu --hosts --ssh --firewall
```

## 3. Installation des services web (Apache)
```bash
# Mettre à jour le système
sudo apt update && sudo apt upgrade -y

# Installer Apache et outils
sudo apt install -y apache2 apache2-utils
sudo apt install -y python3 python3-pip curl wget net-tools

# Démarrer et activer Apache
sudo systemctl start apache2
sudo systemctl enable apache2

# Vérifier le statut
sudo systemctl status apache2
```

## 4. Configuration d'Apache pour les tests DDoS
```bash
# Créer une page de test
sudo nano /var/www/html/test.html
```

Contenu de la page de test :
```html
<!DOCTYPE html>
<html>
<head>
    <title>Ubuntu Target Server</title>
</head>
<body>
    <h1>Ubuntu Target Server - DDoS Test</h1>
    <p>Serveur cible pour tests DDoS</p>
    <p>Adresse IP: 192.168.1.15</p>
    <p>Timestamp: <span id="timestamp"></span></p>
    <script>
        document.getElementById('timestamp').textContent = new Date().toISOString();
    </script>
</body>
</html>
```

```bash
# Configurer les permissions
sudo chown -R www-data:www-data /var/www/html/
sudo chmod -R 755 /var/www/html/
```

## 5. Configuration du monitoring système
```bash
# Créer le répertoire de monitoring
mkdir -p ~/ubuntu_monitor/{scripts,logs}
cd ~/ubuntu_monitor

# Script de monitoring des ressources
nano scripts/monitor_resources.py
```

Contenu du script de monitoring :
```python
#!/usr/bin/env python3
import psutil
import time
import json
from datetime import datetime
import subprocess
import sys

# Configuration
LOG_FILE = "/home/ubuntu/ubuntu_monitor/logs/resources.log"
ALERT_THRESHOLD = {
    'cpu': 80,      # % CPU
    'memory': 80,   # % Memory
    'connections': 500  # Nombre de connexions
}

def get_system_stats():
    """Collecte les statistiques système"""
    stats = {
        'timestamp': datetime.now().isoformat(),
        'cpu_percent': psutil.cpu_percent(interval=1),
        'memory_percent': psutil.virtual_memory().percent,
        'disk_percent': psutil.disk_usage('/').percent,
        'network_connections': len(psutil.net_connections()),
        'load_average': psutil.getloadavg()[0] if hasattr(psutil, 'getloadavg') else 0
    }
    
    # Statistiques réseau
    net_io = psutil.net_io_counters()
    stats['bytes_sent'] = net_io.bytes_sent
    stats['bytes_recv'] = net_io.bytes_recv
    stats['packets_sent'] = net_io.packets_sent
    stats['packets_recv'] = net_io.packets_recv
    
    return stats

def get_apache_stats():
    """Collecte les statistiques Apache"""
    try:
        # Utiliser apache2ctl status pour obtenir les infos
        result = subprocess.run(['apache2ctl', 'status'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            return {'apache_status': 'running', 'apache_info': result.stdout}
        else:
            return {'apache_status': 'error', 'apache_info': result.stderr}
    except:
        return {'apache_status': 'unknown', 'apache_info': ''}

def check_ddos_indicators(stats):
    """Vérifie les indicateurs de DDoS"""
    alerts = []
    
    if stats['cpu_percent'] > ALERT_THRESHOLD['cpu']:
        alerts.append(f"CPU élevé: {stats['cpu_percent']:.1f}%")
    
    if stats['memory_percent'] > ALERT_THRESHOLD['memory']:
        alerts.append(f"Mémoire élevée: {stats['memory_percent']:.1f}%")
    
    if stats['network_connections'] > ALERT_THRESHOLD['connections']:
        alerts.append(f"Connexions élevées: {stats['network_connections']}")
    
    return alerts

def log_stats(stats, alerts):
    """Enregistre les statistiques dans le log"""
    log_entry = {
        'stats': stats,
        'alerts': alerts,
        'is_under_attack': len(alerts) > 0
    }
    
    with open(LOG_FILE, 'a') as f:
        f.write(json.dumps(log_entry) + '\\n')
    
    # Affichage console
    status = "🚨 ATTAQUE DÉTECTÉE" if alerts else "✅ Normal"
    print(f"[{stats['timestamp']}] {status}")
    print(f"  CPU: {stats['cpu_percent']:.1f}% | RAM: {stats['memory_percent']:.1f}% | Connexions: {stats['network_connections']}")
    
    if alerts:
        for alert in alerts:
            print(f"  ⚠️  {alert}")
    
    print("-" * 60)

def main():
    """Boucle principale de monitoring"""
    print("🔍 Démarrage du monitoring Ubuntu (Cible)")
    print(f"📊 Seuils d'alerte: CPU {ALERT_THRESHOLD['cpu']}%, RAM {ALERT_THRESHOLD['memory']}%, Connexions {ALERT_THRESHOLD['connections']}")
    print("=" * 60)
    
    try:
        while True:
            # Collecter les stats
            stats = get_system_stats()
            apache_stats = get_apache_stats()
            stats.update(apache_stats)
            
            # Vérifier les alertes
            alerts = check_ddos_indicators(stats)
            
            # Logger les résultats
            log_stats(stats, alerts)
            
            # Attendre avant la prochaine mesure
            time.sleep(5)
            
    except KeyboardInterrupt:
        print("\\n🛑 Arrêt du monitoring")

if __name__ == "__main__":
    main()
```

## 6. Script de test de connectivité
```bash
nano scripts/test_connectivity.py
```

Contenu :
```python
#!/usr/bin/env python3
import requests
import time
import subprocess
from datetime import datetime

# Configuration
SELF_IP = "192.168.1.15"
DEBIAN_IP = "192.168.223.134"
KALI_IP = "192.168.223.135"
WINDOWS_IP = "192.168.1.8"

def test_web_server():
    """Test du serveur web local"""
    try:
        response = requests.get(f"http://{SELF_IP}/test.html", timeout=5)
        if response.status_code == 200:
            print("✅ Serveur web local: OK")
            return True
        else:
            print(f"❌ Serveur web local: Erreur {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Serveur web local: {e}")
        return False

def test_ping(host, name):
    """Test de ping vers un hôte"""
    try:
        result = subprocess.run(['ping', '-c', '3', host], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            print(f"✅ Ping {name} ({host}): OK")
            return True
        else:
            print(f"❌ Ping {name} ({host}): Échec")
            return False
    except Exception as e:
        print(f"❌ Ping {name} ({host}): {e}")
        return False

def test_ssh(host, username, name):
    """Test de connexion SSH"""
    try:
        result = subprocess.run(['ssh', '-o', 'ConnectTimeout=5', 
                               '-o', 'BatchMode=yes', 
                               f"{username}@{host}", 'echo OK'], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            print(f"✅ SSH {name} ({host}): OK")
            return True
        else:
            print(f"❌ SSH {name} ({host}): Échec")
            return False
    except Exception as e:
        print(f"❌ SSH {name} ({host}): {e}")
        return False

def main():
    """Test de connectivité complet"""
    print("🔗 Test de connectivité Ubuntu")
    print(f"📍 IP Ubuntu: {SELF_IP}")
    print("=" * 50)
    
    results = []
    
    # Test du serveur web local
    results.append(test_web_server())
    
    # Test de ping vers les autres machines
    results.append(test_ping(DEBIAN_IP, "Debian"))
    results.append(test_ping(KALI_IP, "Kali"))
    results.append(test_ping(WINDOWS_IP, "Windows"))
    
    # Test SSH (si configuré)
    results.append(test_ssh(DEBIAN_IP, "sanou", "Debian"))
    # results.append(test_ssh(KALI_IP, "kali", "Kali"))  # Décommentez si SSH configuré
    
    print("=" * 50)
    success_rate = sum(results) / len(results) * 100
    print(f"📊 Taux de réussite: {success_rate:.1f}% ({sum(results)}/{len(results)})")
    
    if success_rate < 100:
        print("⚠️  Certains tests ont échoué. Vérifiez la configuration réseau.")
    else:
        print("🎉 Tous les tests sont passés avec succès!")

if __name__ == "__main__":
    main()
```

## 7. Configuration des logs Apache
```bash
# Configurer la rotation des logs
sudo nano /etc/logrotate.d/apache2-ddos

# Contenu du fichier de rotation :
# /var/log/apache2/*.log {
#     daily
#     missingok
#     rotate 14
#     compress
#     notifempty
#     create 640 root adm
#     sharedscripts
#     postrotate
#         /etc/init.d/apache2 reload > /dev/null
#     endscript
# }
```

## 8. Test de charge basique
```bash
nano scripts/stress_test.py
```

Contenu :
```python
#!/usr/bin/env python3
import subprocess
import time
import sys

def stress_test_cpu(duration=60):
    """Test de stress CPU"""
    print(f"🔥 Démarrage stress test CPU ({duration}s)")
    try:
        subprocess.run(['stress', '--cpu', '2', '--timeout', f'{duration}s'])
        print("✅ Stress test CPU terminé")
    except FileNotFoundError:
        print("❌ 'stress' non installé. Installation...")
        subprocess.run(['sudo', 'apt', 'install', '-y', 'stress'])
        subprocess.run(['stress', '--cpu', '2', '--timeout', f'{duration}s'])

def stress_test_apache():
    """Test de charge Apache avec ab"""
    print("🔥 Test de charge Apache")
    try:
        # Test avec Apache Bench
        subprocess.run(['ab', '-n', '1000', '-c', '10', 
                       f'http://192.168.1.15/test.html'])
        print("✅ Test de charge Apache terminé")
    except FileNotFoundError:
        print("❌ Apache bench non disponible")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        duration = int(sys.argv[1])
    else:
        duration = 30
    
    stress_test_cpu(duration)
    stress_test_apache()
```

## 9. Démarrage des services
```bash
# Rendre les scripts exécutables
chmod +x scripts/*.py

# Démarrer le monitoring (en arrière-plan)
nohup python3 scripts/monitor_resources.py > /dev/null 2>&1 &

# Test de connectivité
python3 scripts/test_connectivity.py

# Vérifier qu'Apache est accessible
curl http://192.168.1.15/test.html
```

## 10. Vérifications finales
```bash
# Statut des services
sudo systemctl status apache2
sudo systemctl status ssh

# Ports ouverts
sudo netstat -tlnp | grep :80
sudo netstat -tlnp | grep :22

# Logs Apache
sudo tail -f /var/log/apache2/access.log
```

## Vérifications
- [ ] SSH fonctionne depuis les autres VMs
- [ ] Apache accessible sur le port 80
- [ ] Script de monitoring fonctionnel
- [ ] Connectivité testée avec autres VMs
- [ ] Logs Apache configurés

**Adresse IP finale**: 192.168.1.15