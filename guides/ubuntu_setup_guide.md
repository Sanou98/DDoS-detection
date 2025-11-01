# Configuration VM Ubuntu (Cible)

## 🖥️ Informations VM
- **Rôle** : Machine cible pour les attaques DDoS
- **IP suggérée** : 192.168.1.10
- **Services** : Apache, SSH, DNS, surveillance système

## 📋 Étapes de Configuration

### 1. Connexion et mise à jour initiale
```bash
# Se connecter à la VM Ubuntu
ssh user@192.168.1.10

# Mise à jour du système
sudo apt update && sudo apt upgrade -y
sudo apt install -y curl wget git vim htop
```

### 2. Configuration réseau
```bash
# Transférer le script de configuration réseau depuis Windows
# (Exécuter depuis Windows PowerShell)
scp scripts/network_config.sh user@192.168.1.10:~/

# Sur Ubuntu, configurer le réseau
chmod +x network_config.sh
sudo ./network_config.sh ubuntu --hosts --ssh

# Vérifier la configuration
ip addr show
ping -c 2 8.8.8.8
```

### 3. Installation des services cibles
```bash
# Installation d'Apache (serveur web)
sudo apt install -y apache2 apache2-utils

# Installation d'autres services cibles
sudo apt install -y bind9 bind9utils bind9-doc
sudo apt install -y openssh-server
sudo apt install -y nginx (optionnel)

# Démarrer et activer Apache
sudo systemctl enable apache2
sudo systemctl start apache2
sudo systemctl status apache2
```

### 4. Configuration d'Apache
```bash
# Créer une page web personnalisée
sudo tee /var/www/html/index.html << 'EOF'
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Ubuntu DDoS Target Server</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; background: #f4f4f4; }
        .container { background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        .status { color: #28a745; font-weight: bold; }
        .service { background: #e9ecef; padding: 10px; margin: 5px 0; border-radius: 4px; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🎯 Ubuntu DDoS Target Server</h1>
        <p class="status">✅ Server Status: ACTIVE</p>
        <p>Cette machine sert de cible pour les tests d'attaque DDoS du système de détection.</p>
        
        <h2>Services Actifs:</h2>
        <div class="service">🌐 Apache HTTP Server (Port 80)</div>
        <div class="service">🔒 SSH Server (Port 22)</div>
        <div class="service">🌍 DNS Server (Port 53)</div>
        <div class="service">📊 Monitoring System</div>
        
        <h2>Informations Système:</h2>
        <p><strong>IP:</strong> 192.168.1.10</p>
        <p><strong>Hostname:</strong> ubuntu-target</p>
        <p><strong>Timestamp:</strong> <span id="timestamp"></span></p>
        
        <script>
            document.getElementById('timestamp').textContent = new Date().toLocaleString();
            setInterval(() => {
                document.getElementById('timestamp').textContent = new Date().toLocaleString();
            }, 1000);
        </script>
    </div>
</body>
</html>
EOF

# Vérifier Apache
curl http://localhost/
```

### 5. Configuration du serveur DNS (BIND9)
```bash
# Configuration basique de BIND9
sudo tee /etc/bind/named.conf.local << 'EOF'
zone "test.local" {
    type master;
    file "/etc/bind/db.test.local";
};
EOF

# Créer le fichier de zone
sudo tee /etc/bind/db.test.local << 'EOF'
$TTL    604800
@       IN      SOA     test.local. root.test.local. (
                              2         ; Serial
                         604800         ; Refresh
                          86400         ; Retry
                        2419200         ; Expire
                         604800 )       ; Negative Cache TTL
;
@       IN      NS      test.local.
@       IN      A       192.168.1.10
www     IN      A       192.168.1.10
EOF

# Redémarrer BIND9
sudo systemctl restart bind9
sudo systemctl enable bind9
```

### 6. Installation des outils de surveillance
```bash
# Outils système
sudo apt install -y htop iotop nethogs
sudo apt install -y python3 python3-pip python3-venv
sudo apt install -y net-tools sysstat

# Créer environnement Python
mkdir -p /home/$USER/ddos-monitoring
cd /home/$USER/ddos-monitoring
python3 -m venv venv
source venv/bin/activate

# Installer dépendances Python
pip install psutil requests pandas numpy
pip install --upgrade pip
```

### 7. Transférer et configurer le script de surveillance
```bash
# Depuis Windows, transférer le script
# (Exécuter depuis Windows PowerShell)
scp scripts/ubuntu_target_scripts.py user@192.168.1.10:/home/user/ddos-monitoring/
scp vm_requirements.txt user@192.168.1.10:/home/user/ddos-monitoring/

# Sur Ubuntu, installer les dépendances
cd /home/$USER/ddos-monitoring
source venv/bin/activate
pip install -r vm_requirements.txt

# Rendre le script exécutable
chmod +x ubuntu_target_scripts.py
```

### 8. Configuration des limites système pour résister aux attaques
```bash
# Optimisations réseau pour résister aux attaques DDoS
sudo tee -a /etc/sysctl.conf << 'EOF'

# Configuration DDoS Protection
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
EOF

# Appliquer les changements
sudo sysctl -p
```

### 9. Configuration Apache mod_status pour monitoring
```bash
# Activer mod_status
sudo a2enmod status

# Créer configuration pour mod_status
sudo tee /etc/apache2/conf-available/server-status.conf << 'EOF'
<Location "/server-status">
    SetHandler server-status
    Require local
    Require ip 192.168.1
</Location>

<Location "/server-info">
    SetHandler server-info
    Require local
    Require ip 192.168.1
</Location>
EOF

# Activer la configuration
sudo a2enconf server-status
sudo systemctl reload apache2

# Tester mod_status
curl http://localhost/server-status?auto
```

### 10. Création des répertoires de logs
```bash
# Créer répertoires pour les logs d'attaque
sudo mkdir -p /var/log/ddos-target
sudo chown $USER:$USER /var/log/ddos-target
chmod 755 /var/log/ddos-target
```

### 11. Scripts de récupération post-attaque
```bash
# Script de récupération automatique
tee /home/$USER/recover_after_attack.sh << 'EOF'
#!/bin/bash
echo "🔄 Récupération post-attaque DDoS..."

# Redémarrer les services
sudo systemctl restart apache2
sudo systemctl restart bind9
sudo systemctl restart ssh

# Nettoyer les connexions réseau
sudo iptables -F INPUT
sudo iptables -F OUTPUT
sudo iptables -F FORWARD

# Vérifier l'état des services
echo "📊 État des services:"
sudo systemctl status apache2 --no-pager -l | head -3
sudo systemctl status bind9 --no-pager -l | head -3

# Statistiques réseau
echo "📈 Statistiques réseau:"
ss -tuln | grep -E ":80|:22|:53"

echo "✅ Récupération terminée"
EOF

chmod +x /home/$USER/recover_after_attack.sh
```

### 12. Service systemd pour surveillance
```bash
# Créer service de surveillance
sudo tee /etc/systemd/system/ddos-target-monitor.service << EOF
[Unit]
Description=DDoS Target Monitoring Service
After=network.target apache2.service

[Service]
Type=simple
User=$USER
WorkingDirectory=/home/$USER/ddos-monitoring
ExecStart=/home/$USER/ddos-monitoring/venv/bin/python ubuntu_target_scripts.py --action monitor --interval 5
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Activer le service (mais ne pas démarrer maintenant)
sudo systemctl daemon-reload
sudo systemctl enable ddos-target-monitor
```

### 13. Configuration du firewall
```bash
# Configuration UFW basique
sudo ufw --force reset

# Permettre SSH
sudo ufw allow 22/tcp

# Permettre HTTP/HTTPS
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp

# Permettre DNS
sudo ufw allow 53/tcp
sudo ufw allow 53/udp

# Permettre ping
sudo ufw allow in on eth0 to any port 1:65535

# Activer le firewall
sudo ufw --force enable
sudo ufw status
```

### 14. Tests de fonctionnement
```bash
# Test des services web
curl -I http://localhost/
curl http://localhost/server-status?auto

# Test DNS
nslookup test.local localhost
dig @localhost test.local

# Test script de surveillance
cd /home/$USER/ddos-monitoring
source venv/bin/activate
python3 ubuntu_target_scripts.py --action setup
python3 ubuntu_target_scripts.py --action monitor --duration 30
```

## ✅ Vérification de l'installation

```bash
# Script de vérification complète
echo "=== Vérification Installation Ubuntu Target ==="
echo "IP: $(ip route get 8.8.8.8 | grep -oP 'src \K\S+')"
echo "Hostname: $(hostname)"

echo -e "\n🌐 Services Web:"
systemctl is-active apache2 && echo "✅ Apache: ACTIF" || echo "❌ Apache: INACTIF"
curl -s -o /dev/null -w "%{http_code}" http://localhost/ | grep 200 > /dev/null && echo "✅ HTTP: OK" || echo "❌ HTTP: ERREUR"

echo -e "\n🔍 Services DNS:"
systemctl is-active bind9 && echo "✅ BIND9: ACTIF" || echo "❌ BIND9: INACTIF"

echo -e "\n🔒 SSH Service:"
systemctl is-active ssh && echo "✅ SSH: ACTIF" || echo "❌ SSH: INACTIF"

echo -e "\n📊 Python Environment:"
source /home/$USER/ddos-monitoring/venv/bin/activate
python3 -c "import psutil, requests; print('✅ Python deps: OK')" || echo "❌ Python deps: ERREUR"

echo -e "\n🔧 Réseau:"
ping -c 1 8.8.8.8 > /dev/null && echo "✅ Internet: OK" || echo "❌ Internet: ERREUR"

echo -e "\n✅ Configuration Ubuntu Target terminée!"
```

## 🔧 Commandes utiles

### Démarrage des services
```bash
# Démarrer surveillance
sudo systemctl start ddos-target-monitor

# Surveillance manuelle
cd /home/$USER/ddos-monitoring && source venv/bin/activate
python3 ubuntu_target_scripts.py --action monitor
```

### Monitoring pendant une attaque
```bash
# Voir les connexions actives
watch -n 1 'netstat -an | grep :80 | wc -l'

# Surveillance CPU/RAM
htop

# Surveillance réseau en temps réel
sudo nethogs eth0

# Logs Apache en temps réel
sudo tail -f /var/log/apache2/access.log
```

### Récupération post-attaque
```bash
# Récupération automatique
./recover_after_attack.sh

# Vérification des services
sudo systemctl status apache2 bind9 ssh

# Nettoyage manuel si nécessaire
sudo systemctl restart apache2
sudo systemctl restart bind9
```

### Simulation de charge normale
```bash
# Générer du trafic HTTP normal
for i in {1..100}; do curl -s http://localhost/ > /dev/null; sleep 0.1; done

# Test de résistance
ab -n 1000 -c 10 http://localhost/
```

---
**🎯 La VM Ubuntu est maintenant prête comme cible pour les tests d'attaque DDoS!**