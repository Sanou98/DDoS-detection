#!/bin/bash

# Configuration réseau pour le système DDoS Detection
# Adresses IP mises à jour
# Ubuntu (Cible): 192.168.1.15
# Debian (Superviseur): 192.168.1.30
# Kali (Attaquant): 192.168.1.20
# Windows (Dashboard): 192.168.1.9

set -e

# Fonction pour afficher les messages colorés
show_info() { echo -e "\033[1;34m[INFO]\033[0m $1"; }
show_success() { echo -e "\033[1;32m[SUCCESS]\033[0m $1"; }
show_error() { echo -e "\033[1;31m[ERROR]\033[0m $1"; }
show_warning() { echo -e "\033[1;33m[WARNING]\033[0m $1"; }

# Fonction pour détecter le système
detect_system() {
    if [ -f /etc/debian_version ]; then
        if grep -q "kali" /etc/os-release 2>/dev/null; then
            echo "kali"
        else
            echo "debian"
        fi
    elif [ -f /etc/lsb-release ] && grep -q "Ubuntu" /etc/lsb-release; then
        echo "ubuntu"
    else
        echo "unknown"
    fi
}

# Configuration du hostname et hosts
configure_hosts() {
    local vm_type=$1
    
    show_info "Configuration du fichier /etc/hosts..."
    
    # Sauvegarde du fichier hosts
    sudo cp /etc/hosts /etc/hosts.backup
    
    # Ajouter les entrées hosts
    sudo tee -a /etc/hosts << EOF

# Configuration DDoS Detection System
192.168.1.15    ubuntu-target
192.168.1.30    debian-supervisor  
192.168.1.20    kali-attacker
192.168.1.9     windows-dashboard
EOF
    
    show_success "Fichier /etc/hosts configuré"
}

# Configuration SSH
configure_ssh() {
    show_info "Configuration SSH..."
    
    # Installer OpenSSH si nécessaire
    if ! command -v ssh >/dev/null 2>&1; then
        sudo apt update
        sudo apt install -y openssh-server openssh-client
    fi
    
    # Démarrer et activer SSH
    sudo systemctl start ssh 2>/dev/null || sudo systemctl start sshd 2>/dev/null || true
    sudo systemctl enable ssh 2>/dev/null || sudo systemctl enable sshd 2>/dev/null || true
    
    # Configuration SSH sécurisée
    sudo mkdir -p /etc/ssh/sshd_config.d
    sudo tee /etc/ssh/sshd_config.d/ddos-config.conf << EOF
# Configuration SSH pour DDoS Detection
PasswordAuthentication yes
PubkeyAuthentication yes
PermitRootLogin no
Port 22
EOF
    
    # Redémarrer SSH
    sudo systemctl restart ssh 2>/dev/null || sudo systemctl restart sshd 2>/dev/null || true
    
    show_success "SSH configuré et démarré"
}

# Configuration firewall
configure_firewall() {
    local vm_type=$1
    
    show_info "Configuration du firewall pour $vm_type..."
    
    # Installer ufw si nécessaire
    if ! command -v ufw >/dev/null 2>&1; then
        sudo apt install -y ufw
    fi
    
    # Configuration de base
    sudo ufw --force reset
    sudo ufw default deny incoming
    sudo ufw default allow outgoing
    
    # Règles spécifiques selon le type de VM
    case $vm_type in
        "ubuntu")
            show_info "Configuration firewall Ubuntu (Cible)..."
            sudo ufw allow from 192.168.1.30 to any port 22    # SSH depuis Debian
            sudo ufw allow from 192.168.1.9 to any port 22     # SSH depuis Windows
            sudo ufw allow 80/tcp                               # HTTP
            sudo ufw allow 443/tcp                              # HTTPS
            sudo ufw allow 53                                   # DNS
            ;;
        "debian")
            show_info "Configuration firewall Debian (Superviseur)..."
            sudo ufw allow 22/tcp                               # SSH
            sudo ufw allow from 192.168.1.15                   # Tout depuis Ubuntu
            sudo ufw allow from 192.168.1.20                   # Tout depuis Kali
            sudo ufw allow from 192.168.1.9                    # Tout depuis Windows
            ;;
        "kali")
            show_info "Configuration firewall Kali (Attaquant)..."
            sudo ufw allow from 192.168.1.30 to any port 22    # SSH depuis Debian
            sudo ufw allow from 192.168.1.9 to any port 22     # SSH depuis Windows
            sudo ufw allow out 80/tcp                           # HTTP sortant
            sudo ufw allow out 443/tcp                          # HTTPS sortant
            ;;
    esac
    
    # Activer le firewall
    sudo ufw --force enable
    
    show_success "Firewall configuré pour $vm_type"
}

# Installation des outils réseau
install_network_tools() {
    show_info "Installation des outils réseau..."
    
    sudo apt update
    sudo apt install -y \
        net-tools \
        iputils-ping \
        traceroute \
        netcat-traditional \
        netcat-openbsd \
        nmap \
        tcpdump \
        htop \
        curl \
        wget \
        git \
        vim
    
    show_success "Outils réseau installés"
}

# Test de connectivité
test_connectivity() {
    show_info "Test de connectivité réseau..."
    
    local targets=("192.168.1.15:ubuntu-target" "192.168.1.30:debian-supervisor" "192.168.1.20:kali-attacker" "192.168.1.9:windows-dashboard")
    local current_ip=$(hostname -I | awk '{print $1}')
    
    echo "IP locale: $current_ip"
    echo "=================================="
    
    for target in "${targets[@]}"; do
        ip=$(echo $target | cut -d: -f1)
        name=$(echo $target | cut -d: -f2)
        
        if [ "$ip" != "$current_ip" ]; then
            echo -n "Test $name ($ip): "
            if ping -c 1 -W 2 "$ip" >/dev/null 2>&1; then
                echo "✅ OK"
            else
                echo "❌ ÉCHEC"
            fi
        fi
    done
    
    echo "=================================="
    show_success "Tests de connectivité terminés"
}

# Fonction principale
main() {
    local vm_type=""
    local configure_hosts_flag=false
    local configure_ssh_flag=false
    
    # Parse des arguments
    while [[ $# -gt 0 ]]; do
        case $1 in
            ubuntu|debian|kali)
                vm_type=$1
                ;;
            --hosts)
                configure_hosts_flag=true
                ;;
            --ssh)
                configure_ssh_flag=true
                ;;
            --help)
                echo "Usage: $0 [ubuntu|debian|kali] [--hosts] [--ssh]"
                echo ""
                echo "Options:"
                echo "  ubuntu|debian|kali  Type de VM à configurer"
                echo "  --hosts            Configurer le fichier /etc/hosts"
                echo "  --ssh              Configurer SSH"
                echo ""
                echo "Exemples:"
                echo "  $0 ubuntu --hosts --ssh"
                echo "  $0 debian --ssh"
                echo "  $0 kali --hosts"
                exit 0
                ;;
            *)
                show_error "Option inconnue: $1"
                exit 1
                ;;
        esac
        shift
    done
    
    # Détecter automatiquement le type de VM si pas spécifié
    if [ -z "$vm_type" ]; then
        vm_type=$(detect_system)
        show_info "Système détecté: $vm_type"
    fi
    
    if [ "$vm_type" = "unknown" ]; then
        show_error "Système non reconnu"
        exit 1
    fi
    
    show_info "Configuration réseau pour $vm_type"
    show_info "Adresses IP du projet:"
    show_info "  Ubuntu (Cible): 192.168.1.15"
    show_info "  Debian (Superviseur): 192.168.1.30"
    show_info "  Kali (Attaquant): 192.168.1.20"
    show_info "  Windows (Dashboard): 192.168.1.9"
    echo ""
    
    # Installation des outils de base
    install_network_tools
    
    # Configuration hosts si demandé
    if [ "$configure_hosts_flag" = true ]; then
        configure_hosts "$vm_type"
    fi
    
    # Configuration SSH si demandé
    if [ "$configure_ssh_flag" = true ]; then
        configure_ssh
    fi
    
    # Configuration firewall
    configure_firewall "$vm_type"
    
    # Test de connectivité
    test_connectivity
    
    show_success "Configuration réseau terminée pour $vm_type!"
    show_info "Vous pouvez maintenant tester la connectivité entre les VMs"
}

# Exécuter le script principal
main "$@"