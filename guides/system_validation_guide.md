# Guide de Test et Validation du Système Complet

## 🎯 Objectif
Valider que toutes les machines virtuelles communiquent correctement et que le pipeline complet fonctionne de bout en bout.

## 📋 Checklist de Validation

### Phase 1: Tests de Connectivité de Base
- [ ] Toutes les VMs pingent entre elles
- [ ] SSH fonctionne vers toutes les VMs
- [ ] Services réseau actifs (Apache, SSH, API)
- [ ] Résolution DNS fonctionnelle

### Phase 2: Tests des Services Individuels  
- [ ] Debian : Capture PCAP fonctionnelle
- [ ] Debian : Conversion PCAP→CSV opérationnelle
- [ ] Ubuntu : Services web et monitoring actifs
- [ ] Kali : Outils d'attaque installés et fonctionnels
- [ ] Windows : API Backend et Dashboard React actifs

### Phase 3: Tests d'Intégration
- [ ] Transfert de données Debian→Windows
- [ ] Pipeline complet : PCAP→CSV→Transfer→ML→Dashboard
- [ ] Alertes temps réel fonctionnelles
- [ ] Orchestration automatique opérationnelle

## 🛠️ Scripts de Test Automatisés

### 1. Test de Connectivité Global

```bash
# À exécuter depuis Windows PowerShell
# Script : test_connectivity.ps1

# Définir les machines
$machines = @{
    "Debian" = "192.168.1.30"
    "Ubuntu" = "192.168.1.10" 
    "Kali" = "192.168.1.20"
}

Write-Host "=== Test de Connectivité Global ===" -ForegroundColor Green

foreach ($name in $machines.Keys) {
    $ip = $machines[$name]
    Write-Host "`nTest $name ($ip):" -ForegroundColor Yellow
    
    # Test ping
    if (Test-Connection -ComputerName $ip -Count 2 -Quiet) {
        Write-Host "  ✅ Ping: OK" -ForegroundColor Green
        
        # Test SSH (port 22)
        $tcpClient = New-Object System.Net.Sockets.TcpClient
        try {
            $tcpClient.ConnectAsync($ip, 22).Wait(3000)
            if ($tcpClient.Connected) {
                Write-Host "  ✅ SSH (22): OK" -ForegroundColor Green
            } else {
                Write-Host "  ❌ SSH (22): FERMÉ" -ForegroundColor Red
            }
        } catch {
            Write-Host "  ❌ SSH (22): ERREUR" -ForegroundColor Red
        } finally {
            $tcpClient.Close()
        }
        
        # Tests spécifiques par machine
        if ($name -eq "Ubuntu") {
            # Test HTTP (port 80)
            try {
                $response = Invoke-WebRequest -Uri "http://$ip" -TimeoutSec 5
                if ($response.StatusCode -eq 200) {
                    Write-Host "  ✅ HTTP (80): OK" -ForegroundColor Green
                } else {
                    Write-Host "  ❌ HTTP (80): ERREUR" -ForegroundColor Red
                }
            } catch {
                Write-Host "  ❌ HTTP (80): INACCESSIBLE" -ForegroundColor Red
            }
        }
        
    } else {
        Write-Host "  ❌ Ping: ÉCHEC - Machine inaccessible" -ForegroundColor Red
    }
}

Write-Host "`n=== Test de Connectivité Terminé ===" -ForegroundColor Green
```

### 2. Test des Services sur Chaque VM

```bash
# Script à exécuter sur chaque VM
# test_local_services.sh

#!/bin/bash
VM_TYPE=$1

if [ -z "$VM_TYPE" ]; then
    echo "Usage: $0 {debian|ubuntu|kali}"
    exit 1
fi

echo "=== Test des Services Locaux - $VM_TYPE ==="

case $VM_TYPE in
    "debian")
        echo "🔍 Tests Debian (Superviseur):"
        
        # Test capture réseau
        echo -n "  Tcpdump: "
        if command -v tcpdump >/dev/null; then
            echo "✅ INSTALLÉ"
        else
            echo "❌ MANQUANT"
        fi
        
        # Test Python et dépendances
        echo -n "  Python + Scapy: "
        if python3 -c "import scapy, pandas, watchdog" 2>/dev/null; then
            echo "✅ OK"
        else
            echo "❌ ERREUR"
        fi
        
        # Test répertoires
        echo -n "  Répertoires: "
        if [ -d "/opt/ddos-detection" ]; then
            echo "✅ OK"
        else
            echo "❌ MANQUANTS"
        fi
        
        # Test script conversion
        echo -n "  Script PCAP→CSV: "
        if [ -f "/opt/ddos-detection/scripts/pcap_to_csv_converter.py" ]; then
            echo "✅ PRÉSENT"
        else
            echo "❌ MANQUANT"
        fi
        ;;
        
    "ubuntu")
        echo "🎯 Tests Ubuntu (Cible):"
        
        # Test Apache
        echo -n "  Apache: "
        if systemctl is-active apache2 >/dev/null; then
            echo "✅ ACTIF"
        else
            echo "❌ INACTIF"
        fi
        
        # Test page web
        echo -n "  Page web: "
        if curl -s http://localhost/ | grep -q "Ubuntu DDoS Target"; then
            echo "✅ OK"
        else
            echo "❌ ERREUR"
        fi
        
        # Test BIND9
        echo -n "  DNS (BIND9): "
        if systemctl is-active bind9 >/dev/null; then
            echo "✅ ACTIF"
        else
            echo "❌ INACTIF"
        fi
        
        # Test script surveillance
        echo -n "  Script surveillance: "
        if [ -f "/home/$USER/ddos-monitoring/ubuntu_target_scripts.py" ]; then
            echo "✅ PRÉSENT"
        else
            echo "❌ MANQUANT"
        fi
        ;;
        
    "kali")
        echo "💀 Tests Kali (Attaquant):"
        
        # Test hping3
        echo -n "  hping3: "
        if command -v hping3 >/dev/null; then
            echo "✅ INSTALLÉ"
        else
            echo "❌ MANQUANT"
        fi
        
        # Test Scapy
        echo -n "  Scapy: "
        if python3 -c "import scapy" 2>/dev/null; then
            echo "✅ OK"
        else
            echo "❌ ERREUR"
        fi
        
        # Test scripts d'attaque
        echo -n "  Scripts d'attaque: "
        if [ -f "/home/$USER/ddos-attacks/kali_attack_scripts.py" ]; then
            echo "✅ PRÉSENTS"
        else
            echo "❌ MANQUANTS"
        fi
        
        # Test menu interactif
        echo -n "  Menu interactif: "
        if [ -f "/home/$USER/attack_menu.sh" ]; then
            echo "✅ PRÉSENT"
        else
            echo "❌ MANQUANT"
        fi
        ;;
esac

echo "=== Test Local Terminé ==="
```

### 3. Test du Pipeline Complet

```bash
# test_complete_pipeline.sh
# À exécuter depuis Debian

#!/bin/bash
echo "=== Test du Pipeline Complet ==="

# Variables
DURATION=30
TARGET_IP="192.168.1.10"
WINDOWS_IP="192.168.1.100"

echo "📡 Phase 1: Génération de trafic test..."

# Générer du trafic normal
echo "Génération de trafic HTTP normal vers Ubuntu..."
for i in {1..20}; do
    curl -s http://$TARGET_IP/ > /dev/null &
    sleep 0.1
done
wait

echo "✅ Trafic normal généré"

echo "📦 Phase 2: Capture PCAP..."

# Capturer le trafic (30 secondes)
PCAP_FILE="/tmp/test_$(date +%Y%m%d_%H%M%S).pcap"
echo "Capture dans: $PCAP_FILE"

sudo timeout $DURATION tcpdump -i eth0 -w $PCAP_FILE host $TARGET_IP &
TCPDUMP_PID=$!

# Générer plus de trafic pendant la capture
sleep 5
echo "Génération de trafic pendant la capture..."
for i in {1..50}; do
    curl -s http://$TARGET_IP/ > /dev/null &
    ping -c 1 $TARGET_IP > /dev/null &
    sleep 0.2
done

wait $TCPDUMP_PID
echo "✅ Capture PCAP terminée"

# Vérifier le fichier PCAP
if [ -s "$PCAP_FILE" ]; then
    echo "✅ Fichier PCAP créé: $(ls -lh $PCAP_FILE | awk '{print $5}')"
else
    echo "❌ Fichier PCAP vide ou manquant"
    exit 1
fi

echo "🔄 Phase 3: Conversion PCAP→CSV..."

# Activer l'environnement Python
cd /opt/ddos-detection
source venv/bin/activate

# Convertir PCAP en CSV
OUTPUT_CSV="/opt/ddos-detection/output/test_$(date +%Y%m%d_%H%M%S).csv"
python3 scripts/pcap_to_csv_converter.py --single-file $PCAP_FILE --output-dir /opt/ddos-detection/output

# Trouver le fichier CSV généré
CSV_FILE=$(ls -t /opt/ddos-detection/output/*.csv 2>/dev/null | head -1)

if [ -f "$CSV_FILE" ]; then
    echo "✅ Conversion réussie: $(basename $CSV_FILE)"
    echo "   Lignes: $(wc -l < $CSV_FILE)"
    echo "   Taille: $(ls -lh $CSV_FILE | awk '{print $5}')"
else
    echo "❌ Échec de conversion CSV"
    exit 1
fi

echo "📤 Phase 4: Test de transfert..."

# Tester le transfert vers Windows
python3 scripts/data_transfer_system.py --mode scan

echo "✅ Pipeline complet testé avec succès!"
echo "Fichiers générés:"
echo "  - PCAP: $PCAP_FILE"
echo "  - CSV:  $CSV_FILE"

# Nettoyage
read -p "Supprimer les fichiers de test? (y/N): " cleanup
if [ "$cleanup" = "y" ] || [ "$cleanup" = "Y" ]; then
    rm -f $PCAP_FILE $CSV_FILE
    echo "✅ Nettoyage terminé"
fi
```

## 🧪 Tests Spécifiques par Composant

### Test 1: Debian (Capture et Conversion)
```bash
# Sur Debian
cd /opt/ddos-detection
source venv/bin/activate

# Test capture manuelle
echo "Test capture 10 secondes..."
sudo timeout 10 tcpdump -i eth0 -w /tmp/test_capture.pcap
ls -lh /tmp/test_capture.pcap

# Test conversion
echo "Test conversion PCAP→CSV..."
python3 scripts/pcap_to_csv_converter.py --single-file /tmp/test_capture.pcap --output-dir /tmp
ls -lh /tmp/*.csv
```

### Test 2: Ubuntu (Services Cibles)
```bash
# Sur Ubuntu
cd /home/$USER/ddos-monitoring
source venv/bin/activate

# Test services web
curl -I http://localhost/
curl http://localhost/server-status?auto

# Test surveillance
python3 ubuntu_target_scripts.py --action monitor --duration 30
```

### Test 3: Kali (Outils d'Attaque)
```bash
# Sur Kali
cd /home/$USER

# Test connectivité cibles
./test_targets.sh

# Test attaque courte (10 secondes)
./syn_flood.sh 192.168.1.10 80 10

# Test script Python
cd ddos-attacks && source venv/bin/activate
sudo python3 kali_attack_scripts.py --target 192.168.1.10 --attack syn --duration 10
```

### Test 4: Windows (API et Dashboard)
```powershell
# Depuis PowerShell Windows
cd "C:\Users\Sanou\Documents\MEMOIRE_M2\pratique\DDoS Detection Dashboard"

# Test API Backend
Write-Host "Test API Backend..."
try {
    $response = Invoke-RestMethod -Uri "http://localhost:5000/api/stats" -Method GET
    Write-Host "✅ API Backend: OK" -ForegroundColor Green
} catch {
    Write-Host "❌ API Backend: ERREUR" -ForegroundColor Red
}

# Test Dashboard React (vérifier si le serveur dev tourne)
try {
    $response = Invoke-WebRequest -Uri "http://localhost:5173" -TimeoutSec 5
    Write-Host "✅ Dashboard React: OK" -ForegroundColor Green
} catch {
    Write-Host "❌ Dashboard React: ERREUR" -ForegroundColor Red
}
```

## ⚡ Test d'Intégration Rapide

Voici une séquence de test rapide à exécuter pour valider l'ensemble :

### 1. Démarrer tous les services (5 minutes)
```bash
# Windows Terminal 1: API Backend
cd api && python ddos_api.py

# Windows Terminal 2: Dashboard React  
npm run dev

# Debian: Démarrer monitoring
sudo systemctl start ddos-monitor

# Ubuntu: Démarrer surveillance
cd /home/user/ddos-monitoring && source venv/bin/activate
python3 ubuntu_target_scripts.py --action monitor &
```

### 2. Test d'attaque simple (2 minutes)
```bash
# Depuis Kali
./syn_flood.sh 192.168.1.10 80 60
```

### 3. Vérifier la détection (1 minute)
- Dashboard Windows doit afficher des alertes
- Logs Ubuntu doivent montrer l'activité
- Debian doit capturer et convertir le trafic
- API doit recevoir les données

## 🔧 Dépannage Fréquent

### Problème: VMs ne se pingent pas
```bash
# Vérifier la configuration réseau sur chaque VM
ip route show
ping -c 1 192.168.1.1  # Gateway
```

### Problème: SSH ne fonctionne pas
```bash
# Sur chaque VM
sudo systemctl status ssh
sudo systemctl restart ssh
```

### Problème: Services web inaccessibles
```bash
# Ubuntu
sudo systemctl status apache2
sudo ufw status
curl http://localhost/
```

### Problème: Dashboard ne reçoit pas de données
```bash
# Windows - vérifier API
curl http://localhost:5000/api/stats

# Vérifier transfert Debian→Windows
ping 192.168.1.100
telnet 192.168.1.100 5000
```

---

<function_calls>
<invoke name="mark_todo_as_done">
<parameter name="todo_ids">["2acff133-a7fc-4ba8-9e44-f342cbe07ce7"]