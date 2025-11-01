#!/bin/bash
"""
Configuration réseau pour les machines virtuelles
À adapter selon votre infrastructure réseau
"""

# Configuration réseau avec vos vraies adresses IP
KALI_IP="192.168.1.20"
UBUNTU_IP="192.168.1.15"
DEBIAN_IP="192.168.1.30"
WINDOWS_IP="192.168.1.8"
GATEWAY_223="192.168.223.1"
GATEWAY_1="192.168.1.1"
DNS="8.8.8.8"

configure_network() {
    local vm_type=$1
    local ip_address=""
    local gateway=""
    
    case $vm_type in
        "kali")
            ip_address=$KALI_IP
            gateway=$GATEWAY_223
            ;;
        "ubuntu")
            ip_address=$UBUNTU_IP
            gateway=$GATEWAY_1
            ;;
        "debian")
            ip_address=$DEBIAN_IP
            gateway=$GATEWAY_223
            ;;
        *)
            echo "Type VM non reconnu: $vm_type"
            exit 1
            ;;
    esac
    
    echo "Configuration réseau pour $vm_type ($ip_address)"
    
    # Sauvegarder la config actuelle
    sudo cp /etc/netplan/00-installer-config.yaml /etc/netplan/00-installer-config.yaml.backup 2>/dev/null || true
    
    # Créer la nouvelle configuration netplan (Ubuntu/Debian)
    if command -v netplan >/dev/null 2>&1; then
        cat << EOF | sudo tee /etc/netplan/01-ddos-config.yaml
network:
  version: 2
  renderer: networkd
  ethernets:
    eth0:
      dhcp4: false
      addresses:
        - $ip_address/24
      gateway4: $gateway
      nameservers:
        addresses:
          - $DNS
          - 8.8.4.4
EOF
        
        sudo netplan apply
        echo "Configuration netplan appliquée"
    
    # Configuration pour Kali (ifupdown)
    elif [ -f /etc/network/interfaces ]; then
        sudo cp /etc/network/interfaces /etc/network/interfaces.backup
        
        cat << EOF | sudo tee /etc/network/interfaces
auto lo
iface lo inet loopback

auto eth0
iface eth0 inet static
    address $ip_address
    netmask 255.255.255.0
    gateway $gateway
    dns-nameservers $DNS 8.8.4.4
EOF
        
        sudo systemctl restart networking
        echo "Configuration ifupdown appliquée"
    fi
    
    # Vérifier la configuration
    sleep 2
    echo "Adresse IP actuelle:"
    ip addr show eth0 | grep inet
    
    # Test de connectivité
    echo "Test de connectivité..."
    ping -c 2 $GATEWAY && echo "✓ Gateway accessible" || echo "✗ Gateway inaccessible"
    ping -c 2 8.8.8.8 && echo "✓ Internet accessible" || echo "✗ Internet inaccessible"
}

# Configurer les entrées /etc/hosts pour toutes les VMs
configure_hosts() {
    echo "Configuration du fichier /etc/hosts"
    
    # Sauvegarder
    sudo cp /etc/hosts /etc/hosts.backup
    
    # Ajouter les entrées pour les VMs
    cat << EOF | sudo tee -a /etc/hosts

# Configuration DDoS Detection System
$KALI_IP    kali-vm     kali
$UBUNTU_IP  ubuntu-vm   ubuntu target
$DEBIAN_IP  debian-vm   debian supervisor  
$WINDOWS_IP windows-vm  windows dashboard
EOF
    
    echo "Fichier /etc/hosts mis à jour"
}

# Configuration SSH pour l'orchestration
configure_ssh() {
    echo "Configuration SSH..."
    
    # Installer openssh si pas présent
    if ! command -v ssh >/dev/null 2>&1; then
        sudo apt update
        sudo apt install -y openssh-client openssh-server
    fi
    
    # Démarrer SSH
    sudo systemctl enable ssh
    sudo systemctl start ssh
    
    # Configuration SSH plus permissive pour les tests
    sudo sed -i 's/#PasswordAuthentication yes/PasswordAuthentication yes/' /etc/ssh/sshd_config
    sudo sed -i 's/PasswordAuthentication no/PasswordAuthentication yes/' /etc/ssh/sshd_config
    sudo systemctl restart ssh
    
    echo "SSH configuré et démarré"
}

# Fonction principale
main() {
    if [ $# -eq 0 ]; then
        echo "Usage: $0 {kali|ubuntu|debian} [--hosts] [--ssh]"
        echo ""
        echo "Options:"
        echo "  --hosts    Configurer /etc/hosts"
        echo "  --ssh      Configurer SSH"
        echo ""
        echo "Exemple:"
        echo "  $0 debian --hosts --ssh"
        exit 1
    fi
    
    local vm_type=$1
    shift
    
    # Configuration de base
    configure_network $vm_type
    
    # Options supplémentaires
    while [[ $# -gt 0 ]]; do
        case $1 in
            --hosts)
                configure_hosts
                shift
                ;;
            --ssh)
                configure_ssh
                shift
                ;;
            *)
                echo "Option inconnue: $1"
                shift
                ;;
        esac
    done
    
    echo ""
    echo "✅ Configuration réseau terminée pour $vm_type"
    echo "   IP: $(ip route get 8.8.8.8 | grep -oP 'src \K\S+')"
    echo ""
    echo "Prochaines étapes:"
    echo "1. Redémarrer la VM si nécessaire"
    echo "2. Tester la connectivité avec les autres VMs"
    echo "3. Continuer avec l'installation des services"
}

# Exécuter si script appelé directement
if [ "${BASH_SOURCE[0]}" == "${0}" ]; then
    main "$@"
fi