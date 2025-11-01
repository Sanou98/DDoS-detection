#!/bin/bash
###############################################################################
# Script de capture réseau pour Ubuntu (Cible)
# Capture le trafic entrant avec tshark et envoie les PCAP vers Debian
#
# Installation requise:
#   sudo apt install tshark sshpass
#
# Usage:
#   sudo ./ubuntu_capture.sh
###############################################################################

# Configuration
INTERFACE="eth0"                             # Interface réseau à surveiller
CAPTURE_DIR="/home/user/network_captures"   # Répertoire local des captures
DEBIAN_USER="user"                           # Utilisateur Debian
DEBIAN_HOST="192.168.1.30"                   # IP Debian superviseur
DEBIAN_DIR="/home/user/captures"             # Répertoire Debian pour les PCAP
CAPTURE_DURATION=60                          # Durée de chaque capture (secondes)
MAX_FILESIZE=100                             # Taille max fichier PCAP (MB)

# Couleurs pour l'affichage
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

###############################################################################
# Fonctions
###############################################################################

print_header() {
    echo -e "${BLUE}╔═══════════════════════════════════════════════════════════╗${NC}"
    echo -e "${BLUE}║  📡 Capture Réseau Ubuntu (Cible)                        ║${NC}"
    echo -e "${BLUE}║  192.168.1.15 → 192.168.1.30 (Debian)                   ║${NC}"
    echo -e "${BLUE}╚═══════════════════════════════════════════════════════════╝${NC}"
    echo
}

check_requirements() {
    echo -e "${YELLOW}🔍 Vérification des prérequis...${NC}"
    
    # Vérifier les permissions root
    if [ "$EUID" -ne 0 ]; then
        echo -e "${RED}❌ Ce script doit être exécuté en tant que root (sudo)${NC}"
        exit 1
    fi
    
    # Vérifier tshark
    if ! command -v tshark &> /dev/null; then
        echo -e "${RED}❌ tshark non installé${NC}"
        echo "   Installez avec: sudo apt install tshark"
        exit 1
    fi
    
    # Vérifier scp
    if ! command -v scp &> /dev/null; then
        echo -e "${RED}❌ scp non installé${NC}"
        echo "   Installez avec: sudo apt install openssh-client"
        exit 1
    fi
    
    # Vérifier l'interface réseau
    if ! ip link show "$INTERFACE" &> /dev/null; then
        echo -e "${RED}❌ Interface $INTERFACE non trouvée${NC}"
        echo "   Interfaces disponibles:"
        ip link show | grep -E '^[0-9]+:' | awk '{print $2}' | sed 's/://g'
        exit 1
    fi
    
    echo -e "${GREEN}✅ Tous les prérequis sont satisfaits${NC}"
}

create_directories() {
    echo -e "${YELLOW}📁 Création des répertoires...${NC}"
    mkdir -p "$CAPTURE_DIR"
    chmod 755 "$CAPTURE_DIR"
    echo -e "${GREEN}✅ Répertoire créé: $CAPTURE_DIR${NC}"
}

test_debian_connection() {
    echo -e "${YELLOW}🔗 Test de connexion vers Debian...${NC}"
    
    if ping -c 2 -W 2 "$DEBIAN_HOST" > /dev/null 2>&1; then
        echo -e "${GREEN}✅ Debian accessible ($DEBIAN_HOST)${NC}"
    else
        echo -e "${RED}❌ Impossible de joindre Debian ($DEBIAN_HOST)${NC}"
        echo "   Vérifiez la connectivité réseau"
        exit 1
    fi
    
    # Test SSH (sans clé, juste pour vérifier que le port est ouvert)
    if timeout 2 bash -c "</dev/tcp/$DEBIAN_HOST/22" 2>/dev/null; then
        echo -e "${GREEN}✅ SSH accessible sur Debian${NC}"
    else
        echo -e "${YELLOW}⚠️  SSH non accessible (port 22 fermé?)${NC}"
    fi
}

start_capture() {
    local capture_file="$1"
    local duration="$2"
    
    echo -e "${BLUE}📡 Démarrage de la capture sur $INTERFACE...${NC}"
    echo "   Fichier: $(basename $capture_file)"
    echo "   Durée: ${duration}s"
    echo "   Taille max: ${MAX_FILESIZE}MB"
    
    # Capture avec tshark
    # -i: interface
    # -a duration: arrêt automatique après X secondes
    # -a filesize: arrêt si fichier > X kilobytes
    # -w: fichier de sortie
    # -f: filtre de capture (optionnel)
    
    tshark -i "$INTERFACE" \
           -a duration:$duration \
           -a filesize:$(($MAX_FILESIZE * 1024)) \
           -w "$capture_file" \
           -f "not host $DEBIAN_HOST" \
           2>&1 | while read line; do
               echo "   $line"
           done
    
    if [ -f "$capture_file" ]; then
        local size=$(du -h "$capture_file" | cut -f1)
        local packets=$(tshark -r "$capture_file" -q -z io,stat,0 2>&1 | grep -oP '\d+ packets' | head -1)
        echo -e "${GREEN}✅ Capture terminée: $size, $packets${NC}"
        return 0
    else
        echo -e "${RED}❌ Échec de la capture${NC}"
        return 1
    fi
}

send_to_debian() {
    local pcap_file="$1"
    
    echo -e "${YELLOW}📤 Envoi vers Debian...${NC}"
    
    # Méthode 1: SCP avec clé SSH (recommandé)
    if scp -o ConnectTimeout=10 -o StrictHostKeyChecking=no \
           "$pcap_file" "${DEBIAN_USER}@${DEBIAN_HOST}:${DEBIAN_DIR}/" 2>/dev/null; then
        echo -e "${GREEN}✅ Fichier envoyé avec succès${NC}"
        return 0
    else
        echo -e "${RED}❌ Échec de l'envoi via SCP${NC}"
        echo "   Configurez l'authentification SSH par clé:"
        echo "   ssh-copy-id ${DEBIAN_USER}@${DEBIAN_HOST}"
        return 1
    fi
}

cleanup_old_captures() {
    echo -e "${YELLOW}🧹 Nettoyage des anciennes captures...${NC}"
    
    # Garder seulement les 10 derniers fichiers
    local count=$(ls -1 "$CAPTURE_DIR"/*.pcap 2>/dev/null | wc -l)
    
    if [ $count -gt 10 ]; then
        ls -1t "$CAPTURE_DIR"/*.pcap | tail -n +11 | xargs rm -f
        echo -e "${GREEN}✅ Anciennes captures supprimées${NC}"
    else
        echo "   Aucun nettoyage nécessaire ($count fichiers)"
    fi
}

monitor_network_stats() {
    echo -e "${BLUE}📊 Statistiques réseau en temps réel:${NC}"
    echo "   Interface: $INTERFACE"
    echo "   Appuyez sur Ctrl+C pour arrêter"
    echo
    
    # Affichage des statistiques en direct
    watch -n 2 "
        echo '=== Statistiques Interface ==='
        ip -s link show $INTERFACE | grep -A 2 'RX:'
        echo
        echo '=== Connexions actives ==='
        netstat -an | grep ESTABLISHED | wc -l
        echo ' connexions établies'
    "
}

###############################################################################
# Main Loop
###############################################################################

main() {
    print_header
    
    check_requirements
    create_directories
    test_debian_connection
    
    echo
    echo -e "${GREEN}🚀 Système de capture prêt${NC}"
    echo
    echo "Options:"
    echo "  1) Démarrer la capture continue"
    echo "  2) Capture unique (60s)"
    echo "  3) Monitorer les statistiques réseau"
    echo "  4) Quitter"
    echo
    read -p "Choix: " choice
    
    case $choice in
        1)
            echo -e "${GREEN}▶️  Mode capture continue activé${NC}"
            echo "   Appuyez sur Ctrl+C pour arrêter"
            echo
            
            capture_count=0
            
            while true; do
                timestamp=$(date +%Y%m%d_%H%M%S)
                capture_file="$CAPTURE_DIR/capture_${timestamp}.pcap"
                
                echo -e "\n${BLUE}═══════════════════════════════════════${NC}"
                echo -e "${BLUE}Capture #$((++capture_count))${NC}"
                echo -e "${BLUE}═══════════════════════════════════════${NC}"
                
                if start_capture "$capture_file" "$CAPTURE_DURATION"; then
                    send_to_debian "$capture_file"
                    cleanup_old_captures
                fi
                
                echo "   Pause de 5 secondes..."
                sleep 5
            done
            ;;
            
        2)
            echo -e "${GREEN}▶️  Capture unique${NC}"
            timestamp=$(date +%Y%m%d_%H%M%S)
            capture_file="$CAPTURE_DIR/capture_${timestamp}.pcap"
            
            if start_capture "$capture_file" "$CAPTURE_DURATION"; then
                send_to_debian "$capture_file"
            fi
            ;;
            
        3)
            monitor_network_stats
            ;;
            
        4)
            echo -e "${YELLOW}👋 Au revoir${NC}"
            exit 0
            ;;
            
        *)
            echo -e "${RED}❌ Choix invalide${NC}"
            exit 1
            ;;
    esac
}

# Gestion de l'interruption (Ctrl+C)
trap 'echo -e "\n${YELLOW}⏹️  Capture arrêtée par l'utilisateur${NC}"; exit 0' INT

# Lancer le programme principal
main
