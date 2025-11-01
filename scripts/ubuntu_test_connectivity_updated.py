#!/usr/bin/env python3
"""
Script de test de connectivité pour Ubuntu (Cible)
Adresses IP mises à jour:
- Ubuntu (Cible): 192.168.1.15
- Debian (Superviseur): 192.168.1.30
- Kali (Attaquant): 192.168.1.20
- Windows (Dashboard): 192.168.1.9
"""

import subprocess
import socket
import time
import sys

def get_local_ip():
    """Récupère l'IP locale"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "Unknown"

def ping_test(host, name=""):
    """Test de ping compatible avec anciennes versions Python"""
    try:
        result = subprocess.run(['ping', '-c', '1', '-W', '2', host], 
                              stdout=subprocess.PIPE, 
                              stderr=subprocess.PIPE,
                              universal_newlines=True)
        return result.returncode == 0
    except Exception as e:
        print(f"Erreur ping {name} ({host}): {e}")
        return False

def test_web_server():
    """Test du serveur web local Apache"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        result = sock.connect_ex(('localhost', 80))
        sock.close()
        return result == 0
    except:
        return False

def test_ssh_connection(host, name=""):
    """Test de connexion SSH"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        result = sock.connect_ex((host, 22))
        sock.close()
        return result == 0
    except Exception as e:
        print(f"Debug SSH {name} ({host}): {e}")
        return False

def test_port_connection(host, port, name="", service=""):
    """Test générique de connexion à un port"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(3)
        result = sock.connect_ex((host, port))
        sock.close()
        return result == 0
    except:
        return False

def main():
    print("🔗 Test de connectivité Ubuntu (Cible)")
    local_ip = get_local_ip()
    print(f"📍 IP Ubuntu: {local_ip}")
    print("=" * 50)
    
    # Configuration des cibles
    targets = {
        "debian": {"ip": "192.168.1.30", "name": "Debian Superviseur"},
        "kali": {"ip": "192.168.1.20", "name": "Kali Attaquant"}, 
        "windows": {"ip": "192.168.1.9", "name": "Windows Dashboard"}
    }
    
    # Tests
    tests_passed = 0
    total_tests = 0
    
    # 1. Test serveur web local
    total_tests += 1
    if test_web_server():
        print("✅ Serveur web local (Apache): OK")
        tests_passed += 1
    else:
        print("❌ Serveur web local (Apache): ÉCHEC")
        print("   💡 Vérifiez: sudo systemctl status apache2")
    
    # 2. Tests de ping vers les autres VMs
    for target_key, target_info in targets.items():
        total_tests += 1
        if ping_test(target_info["ip"], target_info["name"]):
            print(f"✅ Ping {target_info['name']} ({target_info['ip']}): OK")
            tests_passed += 1
        else:
            print(f"❌ Ping {target_info['name']} ({target_info['ip']}): ÉCHEC")
    
    # 3. Tests SSH vers les autres VMs
    ssh_targets = ["debian", "kali"]
    for target_key in ssh_targets:
        if target_key in targets:
            total_tests += 1
            target_info = targets[target_key]
            if test_ssh_connection(target_info["ip"], target_info["name"]):
                print(f"✅ SSH {target_info['name']} ({target_info['ip']}): OK")
                tests_passed += 1
            else:
                print(f"❌ SSH {target_info['name']} ({target_info['ip']}): ÉCHEC")
                print(f"   💡 Vérifiez SSH sur {target_info['name']}")
    
    # 4. Test API Windows Dashboard
    total_tests += 1
    if test_port_connection("192.168.1.9", 3000, "Windows API", "API Dashboard"):
        print("✅ API Windows Dashboard (192.168.1.9:3000): OK")
        tests_passed += 1
    else:
        print("❌ API Windows Dashboard (192.168.1.9:3000): ÉCHEC")
        print("   💡 Démarrez l'API sur Windows: npm run dev")
    
    # 5. Test DNS
    total_tests += 1
    if ping_test("8.8.8.8", "DNS externe"):
        print("✅ Connectivité Internet (DNS): OK")
        tests_passed += 1
    else:
        print("❌ Connectivité Internet (DNS): ÉCHEC")
        print("   💡 Vérifiez la configuration réseau")
    
    print("=" * 50)
    success_rate = (tests_passed / total_tests) * 100
    print(f"📊 Taux de réussite: {success_rate:.1f}% ({tests_passed}/{total_tests})")
    
    if tests_passed == total_tests:
        print("✅ Tous les tests sont passés avec succès!")
        print("🎯 Ubuntu est prêt pour recevoir les attaques DDoS")
    else:
        print("⚠️  Certains tests ont échoué. Vérifications recommandées:")
        if not test_web_server():
            print("   🔧 Apache: sudo systemctl start apache2")
        
        for target_key, target_info in targets.items():
            if not ping_test(target_info["ip"]):
                print(f"   🔧 {target_info['name']}: vérifier la VM et l'IP")
        
        if not test_port_connection("192.168.1.9", 3000):
            print("   🔧 Windows API: démarrer le serveur Dashboard")
    
    print("\n🔍 Informations système:")
    print(f"   • Hostname: {socket.gethostname()}")
    print(f"   • IP locale: {local_ip}")
    
    # Affichage des services locaux
    local_services = [
        (80, "Apache HTTP"),
        (443, "Apache HTTPS"), 
        (22, "SSH")
    ]
    
    print("\n🌐 Services locaux actifs:")
    for port, service in local_services:
        if test_port_connection("localhost", port):
            print(f"   ✅ {service} (port {port})")
        else:
            print(f"   ❌ {service} (port {port})")

if __name__ == "__main__":
    main()