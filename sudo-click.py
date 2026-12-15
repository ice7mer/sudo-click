#!/usr/bin/env python3
"""sudo-click (Flet).
Run:  pip install flet  &&  python3 sudo-click.py
"""
import json
import os
import platform
import re
import shlex
import shutil
import subprocess
import sys
import threading
import time

import flet as ft

# ───────────────────────────── languages & texts ─────────────────────────────
LANGS = [("en", "English"), ("ar", "العربية"), ("es", "Español"), ("fr", "Français"),
         ("de", "Deutsch"), ("ru", "Русский"), ("zh", "中文"), ("pt", "Português")]
CODES = [c for c, _ in LANGS]

# key=en|ar|es|fr|de|ru|zh|pt   (a missing translation falls back to English)
TEXT = """
choose_distro=Which Linux distribution do you use?|ما هي توزيعة لينكس التي تستخدمها؟|¿Qué distribución de Linux usas?|Quelle distribution Linux utilisez-vous ?|Welche Linux-Distribution nutzt du?|Какой дистрибутив Linux вы используете?|你使用哪个 Linux 发行版？|Qual distribuição Linux você usa?
distro_hint=Commands will be adapted to your distribution.|ستُضبط الأوامر حسب توزيعتك.|Los comandos se adaptarán a tu distribución.|Les commandes seront adaptées à votre distribution.|Die Befehle werden an deine Distribution angepasst.|Команды будут адаптированы под ваш дистрибутив.|命令将根据你的发行版进行调整。|Os comandos serão adaptados à sua distribuição.
detected=detected|مكتشفة|detectada|détectée|erkannt|определён|已检测|detectada
tab_home=Overview|نظرة عامة|Resumen|Aperçu|Übersicht|Обзор|概览|Resumo
tab_apps=Uninstall apps|إلغاء تثبيت البرامج|Desinstalar apps|Désinstaller|Apps entfernen|Удаление программ|卸载应用|Desinstalar apps
tab_cmds=Commands|الأوامر|Comandos|Commandes|Befehle|Команды|命令|Comandos
settings=Settings|الإعدادات|Ajustes|Réglages|Einstellungen|Настройки|设置|Configurações
sysinfo=System information|معلومات النظام|Información del sistema|Informations système|Systeminformationen|Информация о системе|系统信息|Informações do sistema
f_distro=Distribution|التوزيعة|Distribución|Distribution|Distribution|Дистрибутив|发行版|Distribuição
f_pm=Package manager|مدير الحزم|Gestor de paquetes|Gestionnaire de paquets|Paketmanager|Менеджер пакетов|包管理器|Gerenciador de pacotes
f_kernel=Kernel|النواة|Kernel|Noyau|Kernel|Ядро|内核|Kernel
f_host=Hostname|اسم الجهاز|Nombre del equipo|Nom d'hôte|Rechnername|Имя хоста|主机名|Nome do host
f_arch=Architecture|المعمارية|Arquitectura|Architecture|Architektur|Архитектура|架构|Arquitetura
f_desktop=Desktop|بيئة سطح المكتب|Escritorio|Bureau|Desktop|Окружение|桌面环境|Desktop
f_cpu=Processor|المعالج|Procesador|Processeur|Prozessor|Процессор|处理器|Processador
f_mem=Memory|الذاكرة|Memoria|Mémoire|Speicher|Память|内存|Memória
f_disk=Disk (/)|القرص (/)|Disco (/)|Disque (/)|Datenträger (/)|Диск (/)|磁盘 (/)|Disco (/)
f_uptime=Uptime|مدة التشغيل|Tiempo activo|Durée d'activité|Laufzeit|Время работы|运行时间|Tempo ativo
st_checking=Checking for updates…|جارٍ فحص التحديثات…|Buscando actualizaciones…|Recherche de mises à jour…|Suche nach Updates…|Проверка обновлений…|正在检查更新…|Verificando atualizações…
st_ok=System is up to date|النظام محدّث|El sistema está actualizado|Le système est à jour|System ist aktuell|Система обновлена|系统已是最新|O sistema está atualizado
st_updates={n} updates available|يوجد {n} تحديث متاح|{n} actualizaciones disponibles|{n} mises à jour disponibles|{n} Updates verfügbar|Доступно обновлений: {n}|有 {n} 个可用更新|{n} atualizações disponíveis
st_stale=Not checked recently, check for updates|لم يُفحص مؤخرًا، افحص التحديثات|Sin comprobar hace tiempo, busca actualizaciones|Pas vérifié récemment, vérifiez les mises à jour|Lange nicht geprüft, suche nach Updates|Давно не проверялось, проверьте обновления|最近未检查，请检查更新|Não verificado recentemente, verifique atualizações
st_unknown=Update status unknown|حالة التحديث غير معروفة|Estado de actualización desconocido|État des mises à jour inconnu|Update-Status unbekannt|Статус обновлений неизвестен|更新状态未知|Estado das atualizações desconhecido
b_update=Update system|تحديث النظام|Actualizar sistema|Mettre à jour|System aktualisieren|Обновить систему|更新系统|Atualizar sistema
b_clean=Clean system|تنظيف النظام|Limpiar sistema|Nettoyer le système|System bereinigen|Очистить систему|清理系统|Limpar sistema
b_check=Check|فحص|Comprobar|Vérifier|Prüfen|Проверить|检查|Verificar
b_refresh=Reload|إعادة تحميل|Recargar|Actualiser|Neu laden|Обновить|刷新|Recarregar
search=Search…|ابحث…|Buscar…|Rechercher…|Suchen…|Поиск…|搜索…|Pesquisar…
show_all=Show all packages (including system)|عرض كل الحزم (مع حزم النظام)|Mostrar todos los paquetes (incl. sistema)|Afficher tous les paquets (système inclus)|Alle Pakete anzeigen (inkl. System)|Показать все пакеты (включая системные)|显示所有软件包（含系统）|Mostrar todos os pacotes (inclusive do sistema)
uninstall=Uninstall|إلغاء التثبيت|Desinstalar|Désinstaller|Deinstallieren|Удалить|卸载|Desinstalar
confirm=Confirm|تأكيد|Confirmar|Confirmer|Bestätigen|Подтвердить|确认|Confirmar
cancel=Cancel|إلغاء|Cancelar|Annuler|Abbrechen|Отмена|取消|Cancelar
protected=Protected|محمي|Protegido|Protégé|Geschützt|Защищён|受保护|Protegido
loading=Loading…|جارٍ التحميل…|Cargando…|Chargement…|Wird geladen…|Загрузка…|加载中…|Carregando…
no_results=Nothing found|لا توجد نتائج|Sin resultados|Aucun résultat|Nichts gefunden|Ничего не найдено|未找到|Nada encontrado
more_hint=Showing the first 300, refine your search.|يعرض أول 300 فقط، حدّد بحثك.|Se muestran los primeros 300: afina la búsqueda.|300 premiers affichés, affinez la recherche.|Erste 300 angezeigt, Suche eingrenzen.|Показаны первые 300, уточните поиск.|仅显示前 300 项，请缩小搜索范围。|Mostrando os 300 primeiros, refine a busca.
custom_ph=Type any command…|اكتب أي أمر…|Escribe cualquier comando…|Tapez une commande…|Beliebigen Befehl eingeben…|Введите любую команду…|输入任意命令…|Digite qualquer comando…
run=Run in terminal|تشغيل في الطرفية|Ejecutar en terminal|Lancer dans le terminal|Im Terminal ausführen|Запустить в терминале|在终端运行|Executar no terminal
confirm_again=Click again to confirm|انقر مجددًا للتأكيد|Pulsa otra vez para confirmar|Cliquez encore pour confirmer|Zum Bestätigen erneut klicken|Нажмите ещё раз|再次点击确认|Clique de novo para confirmar
no_term=No terminal emulator found.|لم يتم العثور على محاكي طرفية.|No se encontró ningún terminal.|Aucun terminal trouvé.|Kein Terminal gefunden.|Терминал не найден.|未找到终端。|Nenhum terminal encontrado.
term_done=Finished. Press Enter to close…|انتهى. اضغط Enter للإغلاق…|Terminado. Pulsa Enter para cerrar…|Terminé. Appuyez sur Entrée pour fermer…|Fertig. Enter zum Schließen drücken…|Готово. Нажмите Enter, чтобы закрыть…|完成。按回车键关闭…|Concluído. Pressione Enter para fechar…
c_pkgs=Packages|الحزم|Paquetes|Paquets|Pakete|Пакеты|软件包|Pacotes
c_univ=Flatpak & Snap
c_net=Network|الشبكة|Red|Réseau|Netzwerk|Сеть|网络|Rede
c_sys=System info|معلومات النظام|Info del sistema|Infos système|Systeminfo|О системе|系统信息|Info do sistema
c_disk=Disk & storage|القرص والتخزين|Disco y almacenamiento|Disque et stockage|Datenträger|Диск и память|磁盘与存储|Disco e armazenamento
c_proc=Processes & services|العمليات والخدمات|Procesos y servicios|Processus et services|Prozesse & Dienste|Процессы и службы|进程与服务|Processos e serviços
c_power=Power|الطاقة|Energía|Alimentation|Energie|Питание|电源|Energia
s_lang=Language|اللغة|Idioma|Langue|Sprache|Язык|语言|Idioma
s_distro=Linux distribution|توزيعة لينكس|Distribución de Linux|Distribution Linux|Linux-Distribution|Дистрибутив Linux|Linux 发行版|Distribuição Linux
s_look=Appearance|المظهر|Apariencia|Apparence|Darstellung|Внешний вид|外观|Aparência
s_theme=Theme|السمة|Tema|Thème|Design|Тема|主题|Tema
th_system=System|النظام|Sistema|Système|System|Системная|跟随系统|Sistema
th_light=Light|فاتح|Claro|Clair|Hell|Светлая|浅色|Claro
th_dark=Dark|داكن|Oscuro|Sombre|Dunkel|Тёмная|深色|Escuro
s_accent=Accent color|لون البرنامج|Color de acento|Couleur d'accent|Akzentfarbe|Цвет акцента|强调色|Cor de destaque
start=Get started|ابدأ الاستخدام|Empezar|Commencer|Los geht's|Начать|开始使用|Começar
back=Back|رجوع|Volver|Retour|Zurück|Назад|返回|Voltar
welcome=Welcome! Pick your language and distribution to begin.|مرحبًا! اختر لغتك وتوزيعتك للبدء.|¡Bienvenido! Elige tu idioma y distribución para empezar.|Bienvenue ! Choisissez votre langue et votre distribution.|Willkommen! Wähle Sprache und Distribution.|Добро пожаловать! Выберите язык и дистрибутив.|欢迎！请选择语言和发行版。|Bem-vindo! Escolha o idioma e a distribuição.
c_user=Your commands|أوامرك|Tus comandos|Vos commandes|Deine Befehle|Ваши команды|我的命令|Seus comandos
add_cmd=Add custom command|إضافة أمر مخصص|Añadir comando propio|Ajouter une commande|Eigenen Befehl hinzufügen|Добавить свою команду|添加自定义命令|Adicionar comando próprio
cmd_name=Button name|اسم الزر|Nombre del botón|Nom du bouton|Name der Schaltfläche|Название кнопки|按钮名称|Nome do botão
cmd_command=Command|الأمر|Comando|Commande|Befehl|Команда|命令|Comando
save=Save|حفظ|Guardar|Enregistrer|Speichern|Сохранить|保存|Salvar
delete=Delete|حذف|Eliminar|Supprimer|Löschen|Удалить|删除|Excluir
"""
STR = dict(line.split("=", 1) for line in TEXT.strip().splitlines())

# ───────────────────────────── distributions & package managers ─────────────
DISTROS = [("debian", "Debian", "apt"), ("ubuntu", "Ubuntu", "apt"), ("mint", "Linux Mint", "apt"),
           ("pop", "Pop!_OS", "apt"), ("fedora", "Fedora", "dnf"), ("rhel", "RHEL / Rocky / Alma", "dnf"),
           ("arch", "Arch Linux", "pacman"), ("manjaro", "Manjaro", "pacman"),
           ("endeavouros", "EndeavourOS", "pacman"), ("opensuse", "openSUSE", "zypper")]
DISTRO_PM = {k: pm for k, _, pm in DISTROS}
ID_MAP = {"debian": "debian", "ubuntu": "ubuntu", "linuxmint": "mint", "pop": "pop", "fedora": "fedora",
          "rhel": "rhel", "rocky": "rhel", "almalinux": "rhel", "centos": "rhel", "arch": "arch",
          "manjaro": "manjaro", "endeavouros": "endeavouros"}

PM = {
    "apt": dict(name="APT", uninstall="sudo apt remove {p}", refresh="sudo apt update",
                update="sudo apt update && sudo apt upgrade -y",
                clean="sudo apt autoremove -y && sudo apt clean"),
    "dnf": dict(name="DNF", uninstall="sudo dnf remove {p}", refresh="sudo dnf makecache",
                update="sudo dnf upgrade --refresh -y",
                clean="sudo dnf autoremove -y && sudo dnf clean all"),
    "pacman": dict(name="pacman", uninstall="sudo pacman -Rns {p}",
                   refresh='checkupdates || echo "Install pacman-contrib to use checkupdates"',
                   update="sudo pacman -Syu",
                   clean='orphans=$(pacman -Qtdq); [ -n "$orphans" ] && sudo pacman -Rns $orphans; sudo pacman -Sc'),
    "zypper": dict(name="zypper", uninstall="sudo zypper remove {p}", refresh="sudo zypper refresh",
                   update="sudo zypper refresh && sudo zypper update -y", clean="sudo zypper clean --all"),
}

# (label en|ar|es|fr|de|ru|zh|pt, command, dangerous?)
# command: "@key" = taken from PM[pm][key];  dict = per package manager;  plain str = any distro
CATALOG = [
    ("c_pkgs", [
        ("Refresh package lists|تحديث قوائم الحزم|Actualizar listas de paquetes|Actualiser les listes de paquets|Paketlisten aktualisieren|Обновить списки пакетов|刷新软件包列表|Atualizar listas de pacotes", "@refresh"),
        ("Update everything|تحديث النظام بالكامل|Actualizar todo|Tout mettre à jour|Alles aktualisieren|Обновить всё|更新全部|Atualizar tudo", "@update"),
        ("List available updates|عرض التحديثات المتاحة|Ver actualizaciones disponibles|Voir les mises à jour|Verfügbare Updates anzeigen|Список обновлений|查看可用更新|Ver atualizações disponíveis",
         {"apt": "apt list --upgradable", "dnf": "dnf check-update", "pacman": "checkupdates", "zypper": "zypper list-updates"}),
        ("Clean unused packages & cache|تنظيف الحزم غير المستخدمة والذاكرة المؤقتة|Limpiar paquetes y caché|Nettoyer paquets et cache|Pakete & Cache bereinigen|Очистить пакеты и кэш|清理无用包和缓存|Limpar pacotes e cache", "@clean"),
        ("Fix broken packages|إصلاح الحزم المعطوبة|Reparar paquetes rotos|Réparer les paquets cassés|Defekte Pakete reparieren|Исправить сломанные пакеты|修复损坏的软件包|Corrigir pacotes quebrados",
         {"apt": "sudo dpkg --configure -a && sudo apt --fix-broken install -y", "zypper": "sudo zypper verify"}),
    ]),
    ("c_univ", [
        ("Update Flatpak apps|تحديث برامج Flatpak|Actualizar Flatpak|Mettre à jour Flatpak|Flatpak aktualisieren|Обновить Flatpak|更新 Flatpak|Atualizar Flatpak", "flatpak update -y"),
        ("Remove unused Flatpak runtimes|حذف مكونات Flatpak غير المستخدمة|Quitar runtimes Flatpak sin uso|Supprimer les runtimes Flatpak inutiles|Ungenutzte Flatpak-Laufzeiten entfernen|Удалить неиспользуемые Flatpak|清理未使用的 Flatpak|Remover runtimes Flatpak sem uso", "flatpak uninstall --unused -y"),
        ("List Flatpak apps|عرض برامج Flatpak|Listar apps Flatpak|Lister les apps Flatpak|Flatpak-Apps auflisten|Список Flatpak|列出 Flatpak 应用|Listar apps Flatpak", "flatpak list"),
        ("Update Snap apps|تحديث برامج Snap|Actualizar Snap|Mettre à jour Snap|Snap aktualisieren|Обновить Snap|更新 Snap|Atualizar Snap", "sudo snap refresh"),
        ("List Snap apps|عرض برامج Snap|Listar apps Snap|Lister les apps Snap|Snap-Apps auflisten|Список Snap|列出 Snap 应用|Listar apps Snap", "snap list"),
    ]),
    ("c_net", [
        ("Show IP addresses|عرض عناوين IP|Ver direcciones IP|Afficher les adresses IP|IP-Adressen anzeigen|Показать IP-адреса|查看 IP 地址|Ver endereços IP", "ip -brief address"),
        ("Show my public IP|عرض عنوان IP العام|Ver mi IP pública|Voir mon IP publique|Öffentliche IP anzeigen|Внешний IP|查看公网 IP|Ver meu IP público", "curl -s https://ifconfig.me; echo"),
        ("Test internet connection|اختبار الاتصال بالإنترنت|Probar conexión a internet|Tester la connexion internet|Internetverbindung testen|Проверить интернет|测试网络连接|Testar conexão com a internet", "ping -c 4 1.1.1.1"),
        ("List Wi-Fi networks|عرض شبكات Wi-Fi|Ver redes Wi-Fi|Voir les réseaux Wi-Fi|WLAN-Netze anzeigen|Список Wi-Fi сетей|查看 Wi-Fi 网络|Ver redes Wi-Fi", "nmcli device wifi list"),
        ("Network status|حالة الشبكة|Estado de la red|État du réseau|Netzwerkstatus|Состояние сети|网络状态|Estado da rede", "nmcli general status"),
        ("Restart network service|إعادة تشغيل خدمة الشبكة|Reiniciar servicio de red|Redémarrer le réseau|Netzwerkdienst neu starten|Перезапустить сеть|重启网络服务|Reiniciar serviço de rede", "sudo systemctl restart NetworkManager"),
        ("Open ports|المنافذ المفتوحة|Puertos abiertos|Ports ouverts|Offene Ports|Открытые порты|开放端口|Portas abertas", "sudo ss -tulpn"),
    ]),
    ("c_sys", [
        ("System summary|ملخص النظام|Resumen del sistema|Résumé du système|Systemübersicht|Сводка о системе|系统摘要|Resumo do sistema", "hostnamectl"),
        ("Kernel version|إصدار النواة|Versión del kernel|Version du noyau|Kernel-Version|Версия ядра|内核版本|Versão do kernel", "uname -a"),
        ("CPU info|معلومات المعالج|Info de la CPU|Infos du processeur|CPU-Info|О процессоре|CPU 信息|Info da CPU", "lscpu"),
        ("Memory usage|استخدام الذاكرة|Uso de memoria|Utilisation mémoire|Speichernutzung|Использование памяти|内存使用|Uso de memória", "free -h"),
        ("Hardware (PCI)", "lspci"),
        ("USB devices|أجهزة USB|Dispositivos USB|Périphériques USB|USB-Geräte|USB-устройства|USB 设备|Dispositivos USB", "lsusb"),
        ("Temperatures|درجات الحرارة|Temperaturas|Températures|Temperaturen|Температуры|温度|Temperaturas", "sensors"),
        ("Boot errors|أخطاء الإقلاع|Errores de arranque|Erreurs de démarrage|Startfehler|Ошибки загрузки|启动错误|Erros de inicialização", "journalctl -p 3 -xb --no-pager | tail -n 50"),
    ]),
    ("c_disk", [
        ("Disk space|المساحة المتاحة|Espacio en disco|Espace disque|Speicherplatz|Свободное место|磁盘空间|Espaço em disco", "df -h"),
        ("Drives & partitions|الأقراص والأقسام|Discos y particiones|Disques et partitions|Laufwerke & Partitionen|Диски и разделы|磁盘与分区|Discos e partições", "lsblk"),
        ("Home folder sizes|أحجام مجلدات المنزل|Tamaño de carpetas|Taille des dossiers|Ordnergrößen|Размеры папок|主目录大小|Tamanho das pastas", "du -sh ~/* 2>/dev/null | sort -h"),
        ("Clean old logs (7 days)|حذف السجلات الأقدم من 7 أيام|Borrar logs de más de 7 días|Purger les logs de plus de 7 jours|Logs älter als 7 Tage löschen|Удалить логи старше 7 дней|清理 7 天前的日志|Apagar logs com mais de 7 dias", "sudo journalctl --vacuum-time=7d"),
        ("Trim SSD|تحسين قرص SSD|Optimizar SSD (TRIM)|Optimiser le SSD (TRIM)|SSD trimmen|TRIM для SSD|优化 SSD (TRIM)|Otimizar SSD (TRIM)", "sudo fstrim -av"),
    ]),
    ("c_proc", [
        ("Live process monitor|مراقبة العمليات|Monitor de procesos|Moniteur de processus|Prozessmonitor|Монитор процессов|进程监控|Monitor de processos", "top"),
        ("Top memory consumers|أكثر البرامج استهلاكًا للذاكرة|Mayor uso de memoria|Plus gros consommateurs de mémoire|Größte Speicherfresser|Больше всего памяти|内存占用最高|Maiores usos de memória", "ps aux --sort=-%mem | head -n 15"),
        ("Failed services|الخدمات الفاشلة|Servicios fallidos|Services en échec|Fehlgeschlagene Dienste|Сбойные службы|失败的服务|Serviços com falha", "systemctl --failed"),
        ("Running services|الخدمات العاملة|Servicios activos|Services actifs|Laufende Dienste|Запущенные службы|运行中的服务|Serviços em execução", "systemctl list-units --type=service --state=running"),
    ]),
    ("c_power", [
        ("Restart computer|إعادة تشغيل الجهاز|Reiniciar equipo|Redémarrer|Neu starten|Перезагрузить|重启电脑|Reiniciar computador", "sudo reboot", True),
        ("Shut down|إيقاف التشغيل|Apagar|Éteindre|Herunterfahren|Выключить|关机|Desligar", "sudo poweroff", True),
    ]),
]

PROT_EXACT = {"apt", "dpkg", "sudo", "bash", "coreutils", "systemd", "dbus", "glibc", "libc6", "grub", "base",
              "linux", "linux-firmware", "pacman", "dnf", "rpm", "zypper", "python3", "python", "gdm", "gdm3",
              "sddm", "lightdm", "xorg", "xorg-server", "network-manager", "networkmanager", "shadow", "util-linux"}
PROT_PREFIX = ("linux-image", "linux-generic", "linux-modules", "kernel", "grub", "systemd", "libc6", "glibc",
               "ubuntu-desktop", "ubuntu-minimal", "ubuntu-standard", "linuxmint", "mint-", "gnome-shell",
               "plasma-desktop", "plasma-workspace", "xserver-xorg", "apt-", "dnf-", "rpm-", "dpkg-", "pam")

TERMS = [("x-terminal-emulator", "-e"), ("gnome-terminal", "--"), ("kgx", "-e"), ("ptyxis", "--"),
         ("konsole", "-e"), ("xfce4-terminal", "-x"), ("mate-terminal", "-x"), ("lxterminal", "-e"),
         ("terminator", "-x"), ("kitty", ""), ("alacritty", "-e"), ("xterm", "-e")]

CONF = os.path.expanduser("~/.config/sudo-click.json")
ACCENTS = ["#22c55e", "#3b82f6", "#8b5cf6", "#ec4899", "#ef4444", "#f97316", "#eab308", "#14b8a6"]
THEMES = {"system": ft.ThemeMode.SYSTEM, "light": ft.ThemeMode.LIGHT, "dark": ft.ThemeMode.DARK}
CAT_ICONS = {"c_user": ft.Icons.STAR, "c_pkgs": ft.Icons.INVENTORY_2, "c_univ": ft.Icons.APPS,
             "c_net": ft.Icons.WIFI, "c_sys": ft.Icons.INFO, "c_disk": ft.Icons.STORAGE,
             "c_proc": ft.Icons.MEMORY, "c_power": ft.Icons.POWER_SETTINGS_NEW}
S = {}            # app state
PG = None         # flet page
RL = threading.Lock()
AUTHOR = "icemer"
VERSION = "2.1.0"

# ───────────────────────────── helpers ─────────────────────────────
def tr(s):
    parts = s.split("|")
    i = CODES.index(S["lang"])
    return parts[i] if i < len(parts) and parts[i] else parts[0]


def t(key):
    return tr(STR[key])


def run(cmd, timeout=60):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                              env={**os.environ, "LC_ALL": "C"})
    except (OSError, subprocess.TimeoutExpired):
        return None


def out(cmd, timeout=60):
    r = run(cmd, timeout)
    return r.stdout.splitlines() if r else []


def read(path):
    try:
        with open(path, encoding="utf-8", errors="ignore") as f:
            return f.read()
    except OSError:
        return ""


def osrel():
    d = {}
    for line in read("/etc/os-release").splitlines():
        k, _, v = line.partition("=")
        d[k] = v.strip('"')
    return d


def detect_distro():
    o = osrel()
    i = o.get("ID", "")
    if i in ID_MAP:
        return ID_MAP[i]
    if i.startswith("opensuse") or i == "sles":
        return "opensuse"
    like = o.get("ID_LIKE", "").split()
    for k, v in (("ubuntu", "ubuntu"), ("debian", "debian"), ("fedora", "fedora"), ("rhel", "rhel"),
                 ("arch", "arch"), ("suse", "opensuse")):
        if k in like:
            return v
    return None


def is_protected(pkg):
    p = pkg.lower()
    return p in PROT_EXACT or p.startswith(PROT_PREFIX)


def has_tool(cmd):
    toks = [w for w in cmd.split() if w != "sudo"]
    first = toks[0] if toks else ""
    return shutil.which(first) is not None if re.fullmatch(r"[\w.+-]+", first) else True


def resolve(cmd, pm):
    if isinstance(cmd, dict):
        return cmd.get(pm)
    return PM[pm][cmd[1:]] if cmd.startswith("@") else cmd


def term(cmd):
    """Open a real terminal, run cmd, keep the window open (sudo asks for the password there)."""
    script = f"{cmd}; echo; read -rp {shlex.quote(t('term_done'))}"
    for tm, flag in TERMS:
        if shutil.which(tm):
            try:
                subprocess.Popen([tm] + ([flag] if flag else []) + ["bash", "-c", script])
                return
            except OSError:
                continue
    S["msg"] = t("no_term")
    render()


def res(*parts):
    """Path to a bundled resource (works from source and from a PyInstaller build)."""
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, *parts)


def save_conf():
    try:
        os.makedirs(os.path.dirname(CONF), exist_ok=True)
        with open(CONF, "w", encoding="utf-8") as f:
            json.dump({"lang": S["lang"], "distro": S.get("distro"), "theme": S["theme"],
                       "accent": S["accent"], "custom": S["custom"]}, f, ensure_ascii=False)
    except OSError:
        pass

def sysinfo():
    o = osrel()
    mi = {}
    for line in read("/proc/meminfo").splitlines():
        k, _, v = line.partition(":")
        if v.split():
            mi[k] = int(v.split()[0])
    total = mi.get("MemTotal", 0) / 1048576
    used = total - mi.get("MemAvailable", 0) / 1048576
    du = shutil.disk_usage("/")
    cpu = next((l.split(":", 1)[1].strip() for l in read("/proc/cpuinfo").splitlines()
                if l.startswith("model name")), "-")
    try:
        secs = int(float(read("/proc/uptime").split()[0]))
    except (IndexError, ValueError):
        secs = 0
    return [
        ("f_distro", o.get("PRETTY_NAME", S["distro"])), ("f_pm", PM[S["pm"]]["name"]),
        ("f_kernel", platform.release()), ("f_host", platform.node()), ("f_arch", platform.machine()),
        ("f_desktop", os.environ.get("XDG_CURRENT_DESKTOP", "-")), ("f_cpu", cpu),
        ("f_mem", f"{used:.1f} / {total:.1f} GiB"),
        ("f_disk", f"{du.used / 1e9:.0f} / {du.total / 1e9:.0f} GB ({du.used * 100 // du.total}%)"),
        ("f_uptime", f"{secs // 86400}d {secs % 86400 // 3600}h {secs % 3600 // 60}m"),
    ]


def compute_status(pm):
    """Returns (state, n) with state in ok / updates / stale / unknown."""
    n, stale = 0, False
    if pm == "apt":
        n = sum("upgradable" in l for l in out(["apt", "list", "--upgradable"]))
        for f in ("/var/lib/apt/periodic/update-success-stamp", "/var/lib/apt/lists"):
            if os.path.exists(f):
                stale = time.time() - os.path.getmtime(f) > 7 * 86400
                break
    elif pm == "dnf":
        r = run(["dnf", "check-update", "-q"], 180)
        if r is None or r.returncode not in (0, 100):
            return "unknown", 0
        n = len(re.findall(r"^\S+\.\S+\s+\S+\s+\S+\s*$", r.stdout.split("Obsoleting")[0], re.M))
    elif pm == "pacman":
        r = run(["checkupdates"], 120) if shutil.which("checkupdates") else None
        if r is None or r.returncode not in (0, 2):
            return "unknown", 0
        n = len(r.stdout.splitlines())
    else:
        r = run(["zypper", "-q", "--non-interactive", "list-updates"], 120)
        if r is None:
            return "unknown", 0
        n = sum(l.startswith(("v ", "v|")) for l in r.stdout.splitlines())
    if shutil.which("flatpak"):
        n += len(out(["flatpak", "remote-ls", "--updates", "--app"]))
    return ("updates" if n else "stale" if stale else "ok"), n


def parse_desktop(path):
    name, ok, inside = None, True, False
    for line in read(path).splitlines():
        line = line.strip()
        if line.startswith("["):
            if inside:
                break
            inside = line == "[Desktop Entry]"
        elif inside:
            if line.startswith("Name=") and name is None:
                name = line[5:]
            elif line in ("NoDisplay=true", "Hidden=true") or (line.startswith("Type=") and line != "Type=Application"):
                ok = False
    return name if ok and name else None


def owners(pm, paths):
    """Map .desktop file -> owning package."""
    res = {}
    if pm == "apt":
        for i in range(0, len(paths), 300):
            for l in out(["dpkg", "-S", *paths[i:i + 300]], 120):
                left, _, p = l.partition(": /")
                if p:
                    res["/" + p] = left.split(",")[0].split(":")[0].strip()
    elif pm in ("dnf", "zypper"):
        for i in range(0, len(paths), 300):
            chunk = paths[i:i + 300]
            lines = out(["rpm", "-qf", "--qf", "%{NAME}\\n", *chunk], 120)
            if len(lines) != len(chunk):  # a file with several owners shifts the lines
                lines = [(out(["rpm", "-qf", "--qf", "%{NAME}\\n", p]) or ["not owned"])[0] for p in chunk]
            res.update({p: l for p, l in zip(chunk, lines) if "not owned" not in l})
    else:
        for p in paths:
            l = out(["pacman", "-Qoq", p])
            if l:
                res[p] = l[0]
    return res


def collect_apps(pm, show_all):
    apps, seen = [], set()

    def add(name, pkg, src, cmd, prot):
        apps.append(dict(name=name, pkg=pkg, src=src, cmd=cmd, protected=prot, key=f"{src}:{pkg}"))
        seen.add(pkg)

    d = "/usr/share/applications"
    files = sorted(os.path.join(d, f) for f in os.listdir(d) if f.endswith(".desktop")) if os.path.isdir(d) else []
    names = {p: parse_desktop(p) for p in files}
    names = {p: n for p, n in names.items() if n}
    own = owners(pm, list(names))
    for p, n in sorted(names.items(), key=lambda x: x[1].lower()):
        pkg = own.get(p)
        if pkg and pkg not in seen:
            add(n, pkg, PM[pm]["name"], PM[pm]["uninstall"].format(p=shlex.quote(pkg)), is_protected(pkg))
    if show_all:
        listing = {"apt": ["apt-mark", "showmanual"], "pacman": ["pacman", "-Qeq"]}.get(
            pm, ["rpm", "-qa", "--qf", "%{NAME}\\n"])
        for pkg in sorted(set(out(listing, 120))):
            if pkg not in seen:
                add(pkg, pkg, PM[pm]["name"], PM[pm]["uninstall"].format(p=shlex.quote(pkg)), is_protected(pkg))
    if shutil.which("flatpak"):
        for l in out(["flatpak", "list", "--app", "--columns=name,application"]):
            n, _, appid = l.partition("\t")
            if appid:
                add(n, appid, "Flatpak", f"flatpak uninstall {shlex.quote(appid)}", False)
    if shutil.which("snap"):
        for l in out(["snap", "list"])[1:]:
            w = l.split()
            if w and w[0] not in ("core", "core18", "core20", "core22", "core24", "bare", "snapd"):
                add(w[0], w[0], "Snap", f"sudo snap remove {shlex.quote(w[0])}", False)
    return sorted(apps, key=lambda a: a["name"].lower())


# ───────────────────────────── loaders ─────────────────────────────
def refresh():
    if S.get("screen") == "main":
        render()


def reload_status():
    S["status"] = None

    def work():
        S["status"] = compute_status(S["pm"])
        refresh()
    threading.Thread(target=work, daemon=True).start()


def reload_apps():
    S["apps"] = None

    def work():
        S["apps"] = collect_apps(S["pm"], S["show_all"])
        refresh()
    threading.Thread(target=work, daemon=True).start()


# ───────────────────────────── UI ─────────────────────────────
def card(content, **kw):
    return ft.Container(content, padding=16, border_radius=16, bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST, **kw)


def choice(label, selected, on_click, icon=None):
    kw = dict(bgcolor=ft.Colors.PRIMARY, color=ft.Colors.ON_PRIMARY) if selected else {}
    return ft.Button(label, icon=icon, on_click=on_click, **kw)


def logo(size):
    return ft.Image(src="/icon.png", width=size, height=size,
                    error_content=ft.Icon(ft.Icons.TERMINAL, size=size * 0.8))


def title_row(key, icon):
    return ft.Row([ft.Icon(icon, size=20), ft.Text(t(key), size=16, weight=ft.FontWeight.BOLD)], spacing=8)

def home():
    st = S["status"]
    if st is None:
        icon, color, txt = ft.Icons.SYNC, ft.Colors.BLUE, t("st_checking")
    else:
        state, n = st
        icon, color, txt = {
            "ok": (ft.Icons.CHECK_CIRCLE, ft.Colors.GREEN, t("st_ok")),
            "updates": (ft.Icons.SYSTEM_UPDATE, ft.Colors.ORANGE, t("st_updates").format(n=n)),
            "stale": (ft.Icons.SCHEDULE, ft.Colors.AMBER, t("st_stale")),
            "unknown": (ft.Icons.HELP, ft.Colors.GREY, t("st_unknown")),
        }[state]
    pm = S["pm"]

    def reload(e):
        S["info"] = sysinfo()
        reload_status()
        render()

    pill = ft.Container(ft.Row([ft.Icon(icon, color=color), ft.Text(txt, size=15, color=color,
                                                                      weight=ft.FontWeight.BOLD)],
                               tight=True), padding=10, border_radius=24, bgcolor=ft.Colors.SURFACE)
    buttons = ft.Row([
        ft.Button(t("b_update"), icon=ft.Icons.SYSTEM_UPDATE_ALT, on_click=lambda e: term(PM[pm]["update"])),
        ft.Button(t("b_clean"), icon=ft.Icons.CLEANING_SERVICES, on_click=lambda e: term(PM[pm]["clean"])),
        ft.Button(t("b_check"), icon=ft.Icons.UPDATE, on_click=lambda e: term(PM[pm]["refresh"])),
        ft.Button(t("b_refresh"), icon=ft.Icons.REFRESH, on_click=reload),
    ], wrap=True, spacing=10, run_spacing=10)
    hero = ft.Container(
        ft.Column([
            ft.Row([logo(48), ft.Text(S["info"][0][1], size=24, weight=ft.FontWeight.BOLD,
                                      color=ft.Colors.ON_PRIMARY_CONTAINER, expand=True)], spacing=12),
            ft.Row([pill]), buttons], spacing=14),
        padding=20, border_radius=20,
        gradient=ft.LinearGradient(begin=ft.Alignment.TOP_LEFT, end=ft.Alignment.BOTTOM_RIGHT,
                                   colors=[ft.Colors.PRIMARY_CONTAINER, ft.Colors.SECONDARY_CONTAINER]))
    info = [ft.Row([ft.Text(t(k), color=ft.Colors.ON_SURFACE_VARIANT, width=170),
                    ft.Text(v, selectable=True, expand=True)]) for k, v in S["info"]]
    return ft.Column([
        hero,
        card(ft.Column([title_row("sysinfo", ft.Icons.INFO), *info], spacing=8)),
    ], scroll=ft.ScrollMode.AUTO, expand=True, spacing=14)

def app_row(a, fill):
    def ask(e):
        S["confirm"] = a["key"]
        fill()

    def cancel(e):
        S["confirm"] = None
        fill()

    def go(e):
        S["confirm"] = None
        term(a["cmd"])
        fill()

    if a["protected"]:
        action = ft.Row([ft.Icon(ft.Icons.LOCK, size=16, color=ft.Colors.GREY),
                         ft.Text(t("protected"), color=ft.Colors.GREY)], spacing=4)
    elif S["confirm"] == a["key"]:
        action = ft.Row([ft.Button(t("confirm"), bgcolor=ft.Colors.RED, color=ft.Colors.WHITE, on_click=go),
                         ft.TextButton(t("cancel"), on_click=cancel)])
    else:
        action = ft.Button(t("uninstall"), icon=ft.Icons.DELETE, color=ft.Colors.RED, on_click=ask)
    return ft.Container(
        ft.Row([ft.Column([ft.Text(a["name"], weight=ft.FontWeight.BOLD),
                           ft.Text(f"{a['pkg']} · {a['src']}", size=12, color=ft.Colors.ON_SURFACE_VARIANT)],
                          spacing=0, expand=True), action],
               vertical_alignment=ft.CrossAxisAlignment.CENTER),
        padding=10, border_radius=8, bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST)


def apps_tab():
    lv = ft.ListView(expand=True, spacing=6)

    def build():
        if S["apps"] is None:
            lv.controls = [ft.Row([ft.ProgressRing(width=20, height=20), ft.Text(t("loading"))])]
            return
        q = S["q_apps"].lower()
        items = [a for a in S["apps"] if q in a["name"].lower() or q in a["pkg"].lower()]
        lv.controls = [app_row(a, fill) for a in items[:300]] or [ft.Text(t("no_results"))]
        if len(items) > 300:
            lv.controls.append(ft.Text(t("more_hint"), color=ft.Colors.ON_SURFACE_VARIANT))

    def fill():
        build()
        PG.update()

    def on_q(e):
        S["q_apps"] = e.control.value
        fill()

    def on_all(e):
        S["show_all"] = e.control.value
        reload_apps()
        render()

    build()
    return ft.Column([
        ft.Row([ft.TextField(hint_text=t("search"), prefix_icon=ft.Icons.SEARCH, value=S["q_apps"],
                             expand=True, on_change=on_q),
                ft.IconButton(icon=ft.Icons.REFRESH, on_click=lambda e: (reload_apps(), render()))]),
        ft.Checkbox(label=t("show_all"), value=S["show_all"], on_change=on_all),
        lv], expand=True)


def cmds_tab():
    lv = ft.ListView(expand=True, spacing=8)

    def cmd_btn(label, c, danger):
        armed = danger and S["danger"] == c

        def click(e):
            if danger and not armed:
                S["danger"] = c
                fill()
                return
            S["danger"] = None
            term(c)
            fill()
        kw = dict(bgcolor=ft.Colors.RED, color=ft.Colors.WHITE) if armed else {}
        return ft.Button(t("confirm_again") if armed else label, tooltip=c, on_click=click, **kw)

    def user_btn(u):
        def delete(e):
            S["custom"].remove(u)
            save_conf()
            fill()
        return ft.Row([ft.Button(u["name"], tooltip=u["cmd"], on_click=lambda e: term(u["cmd"])),
                       ft.IconButton(icon=ft.Icons.DELETE_OUTLINE, icon_size=18, tooltip=t("delete"),
                                     on_click=delete)], spacing=0)

    def build():
        pm, q = S["pm"], S["q_cmds"].lower()
        ctrls = []
        mine = [u for u in S["custom"] if not q or q in u["name"].lower() or q in u["cmd"].lower()
                or q in STR["c_user"].lower()]
        if mine:
            ctrls += [title_row("c_user", CAT_ICONS["c_user"]),
                      ft.Row([user_btn(u) for u in mine], wrap=True, spacing=8, run_spacing=8)]
        for ck, items in CATALOG:
            btns = []
            for lab, cmd, *flag in items:
                c = resolve(cmd, pm)
                if not c or not has_tool(c):
                    continue
                if q and q not in lab.lower() and q not in c.lower() and q not in STR[ck].lower():
                    continue
                btns.append(cmd_btn(tr(lab), c, bool(flag)))
            if btns:
                ctrls += [title_row(ck, CAT_ICONS[ck]), ft.Row(btns, wrap=True, spacing=8, run_spacing=8)]
        lv.controls = ctrls or [ft.Text(t("no_results"))]

    def fill():
        build()
        PG.update()

    def on_q(e):
        S["q_cmds"] = e.control.value
        fill()

    def toggle(e):
        S["add_open"] = not S["add_open"]
        render()

    custom = ft.TextField(hint_text=t("custom_ph"), expand=True)

    def run_custom(e):
        if custom.value and custom.value.strip():
            term(custom.value.strip())

    custom.on_submit = run_custom
    name_f = ft.TextField(label=t("cmd_name"))
    cmd_f = ft.TextField(label=t("cmd_command"))

    def save(e):
        n, c = (name_f.value or "").strip(), (cmd_f.value or "").strip()
        if n and c:
            S["custom"].append(dict(name=n, cmd=c))
            save_conf()
            S["add_open"] = False
            render()

    form = card(ft.Column([
        ft.Text(t("add_cmd"), weight=ft.FontWeight.BOLD), name_f, cmd_f,
        ft.Row([ft.Button(t("save"), icon=ft.Icons.CHECK, on_click=save),
                ft.TextButton(t("cancel"), on_click=toggle)])], spacing=10)) if S["add_open"] else None
    build()
    return ft.Column([c for c in [
        ft.TextField(hint_text=t("search"), prefix_icon=ft.Icons.SEARCH, value=S["q_cmds"], on_change=on_q),
        ft.Row([custom, ft.Button(t("run"), icon=ft.Icons.TERMINAL, on_click=run_custom)]),
        ft.Row([ft.Button(t("add_cmd"), icon=ft.Icons.ADD, on_click=toggle)]),
        form, lv] if c is not None], expand=True, spacing=10)

def go_tab(i):
    S.update(tab=i, msg="", confirm=None, danger=None)
    render()


def open_settings():
    S.update(screen="settings", welcome=False)
    render()


def main_screen():
    tabs = [("tab_home", ft.Icons.HOME), ("tab_apps", ft.Icons.DELETE_SWEEP), ("tab_cmds", ft.Icons.TERMINAL)]
    bar = [choice(t(k), S["tab"] == i, lambda e, i=i: go_tab(i), ic) for i, (k, ic) in enumerate(tabs)]
    head = ft.Row([logo(36), ft.Text("sudo-click", size=20, weight=ft.FontWeight.BOLD, expand=True),
                   ft.IconButton(icon=ft.Icons.SETTINGS, tooltip=t("settings"),
                                 on_click=lambda e: open_settings())], spacing=10)
    parts = [head, ft.Row(bar, wrap=True)]
    if S["msg"]:
        parts.append(ft.Text(S["msg"], color=ft.Colors.RED))
    parts.append([home, apps_tab, cmds_tab][S["tab"]]())
    parts.append(ft.Text(f"sudo-click v{VERSION} · by {AUTHOR}", size=12, color=ft.Colors.ON_SURFACE_VARIANT))
    return ft.Column(parts, expand=True, spacing=12)





def settings_screen():
    welcome, found = S["welcome"], detect_distro()

    def set_lang(code):
        S["lang"] = code
        save_conf()
        render()

    def set_distro(key):
        S.update(distro=key, pm=DISTRO_PM[key])
        save_conf()
        if not welcome:
            S["info"] = sysinfo()
            reload_status()
            reload_apps()
        render()

    def set_theme(v):
        S["theme"] = v
        save_conf()
        render()

    def set_accent(c):
        S["accent"] = c
        save_conf()
        render()

    def leave(e):
        if welcome:
            start_main()
        else:
            S["screen"] = "main"
            render()

    head = ft.Row([
        ft.Container(logo(40)) if welcome else ft.IconButton(icon=ft.Icons.ARROW_BACK, tooltip=t("back"), on_click=leave),
        ft.Text(t("settings"), size=22, weight=ft.FontWeight.BOLD, expand=True)], spacing=10)
    lang_card = card(ft.Column([
        title_row("s_lang", ft.Icons.LANGUAGE),
        ft.Row([choice(name, S["lang"] == code, lambda e, c=code: set_lang(c)) for code, name in LANGS],
               wrap=True, spacing=8, run_spacing=8)], spacing=12))
    distro_card = card(ft.Column([
        title_row("s_distro", ft.Icons.TERMINAL),
        ft.Text(t("distro_hint"), size=12, color=ft.Colors.ON_SURFACE_VARIANT),
        ft.Row([choice(name + (f"  ✓ {t('detected')}" if key == found else ""), S.get("distro") == key,
                       lambda e, k=key: set_distro(k)) for key, name, _ in DISTROS],
               wrap=True, spacing=8, run_spacing=8)], spacing=12))
    look_card = card(ft.Column([
        title_row("s_look", ft.Icons.PALETTE),
        ft.Text(t("s_theme"), color=ft.Colors.ON_SURFACE_VARIANT),
        ft.Row([choice(t("th_" + v), S["theme"] == v, lambda e, v=v: set_theme(v), ic)
                for v, ic in (("system", ft.Icons.BRIGHTNESS_AUTO), ("light", ft.Icons.LIGHT_MODE),
                              ("dark", ft.Icons.DARK_MODE))], wrap=True, spacing=8, run_spacing=8),
        ft.Text(t("s_accent"), color=ft.Colors.ON_SURFACE_VARIANT),
        ft.Row([ft.IconButton(icon=ft.Icons.CHECK_CIRCLE if S["accent"] == c else ft.Icons.CIRCLE,
                              icon_color=c, icon_size=36, on_click=lambda e, c=c: set_accent(c))
                for c in ACCENTS], wrap=True, spacing=4)], spacing=12))
    parts = [head]
    if welcome:
        parts.append(ft.Text(t("welcome"), color=ft.Colors.ON_SURFACE_VARIANT))
    parts += [lang_card, distro_card, look_card]
    if welcome:
        parts.append(ft.Row([ft.Button(t("start"), icon=ft.Icons.PLAY_ARROW, on_click=leave,
                                       disabled=not S.get("distro"))]))
    return ft.Column(parts, scroll=ft.ScrollMode.AUTO, expand=True, spacing=14)

def render():
    with RL:
        try:
            PG.rtl = S["lang"] == "ar"
        except Exception:
            pass
        PG.theme = ft.Theme(color_scheme_seed=S["accent"])
        PG.dark_theme = ft.Theme(color_scheme_seed=S["accent"])
        PG.theme_mode = THEMES[S["theme"]]
        PG.clean()
        PG.add({"settings": settings_screen, "main": main_screen}[S["screen"]]())
        PG.update()

def start_main():
    S.update(screen="main", welcome=False, tab=0, msg="", confirm=None, danger=None, q_apps="", q_cmds="",
             show_all=False, add_open=False, info=sysinfo())
    reload_status()
    reload_apps()
    render()

def main(page: ft.Page):
    global PG
    PG = page
    page.title = "sudo-click"
    page.padding = 16
    page.window.width, page.window.height = 900, 720
    try:
        conf = json.loads(read(CONF) or "{}")
        if not isinstance(conf, dict):
            conf = {}
    except (ValueError, TypeError):
        conf = {}
    sys_lang = os.environ.get("LANG", "en")[:2]
    saved_custom = conf.get("custom", [])
    if not isinstance(saved_custom, list):
        saved_custom = []
    custom = [dict(name=str(u["name"]), cmd=str(u["cmd"])) for u in saved_custom
              if isinstance(u, dict) and u.get("name") and u.get("cmd")]
    S.update(lang=conf.get("lang") if conf.get("lang") in CODES else (sys_lang if sys_lang in CODES else "en"),
             theme=conf.get("theme") if conf.get("theme") in THEMES else "system",
             accent=conf.get("accent") if conf.get("accent") in ACCENTS else ACCENTS[0],
             custom=custom, screen="settings", welcome=True, msg="", confirm=None, danger=None,
             q_apps="", q_cmds="", show_all=False, add_open=False, status=None, apps=None, info=[])
    if conf.get("distro") in DISTRO_PM:
        S.update(distro=conf["distro"], pm=DISTRO_PM[conf["distro"]])
        start_main()
    else:
        found = detect_distro()  # pre-selected, but the user confirms it on the settings page
        S.update(distro=found, pm=DISTRO_PM.get(found, "apt"))
        render()

if __name__ == "__main__":
    assets_dir = res("assets")
    ft.run(main, assets_dir=assets_dir if os.path.isdir(assets_dir) else None)
