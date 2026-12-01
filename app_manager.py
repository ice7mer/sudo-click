#!/usr/bin/env python3
"""sudo-click (Flet).
Run:  pip install flet  &&  python3 linux_app_manager.py
"""
import json
import os
import platform
import re
import shlex
import shutil
import subprocess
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
settings=Language & distribution|اللغة والتوزيعة|Idioma y distribución|Langue et distribution|Sprache & Distribution|Язык и дистрибутив|语言和发行版|Idioma e distribuição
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
b_check=Check for updates|فحص التحديثات|Buscar actualizaciones|Vérifier les mises à jour|Nach Updates suchen|Проверить обновления|检查更新|Verificar atualizações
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
S = {}            # app state
PG = None         # flet page
RL = threading.Lock()
AUTHOR = "ice7mer"
VERSION = "2.0.0"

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


def save_conf():
    try:
        os.makedirs(os.path.dirname(CONF), exist_ok=True)
        with open(CONF, "w") as f:
            json.dump({"lang": S["lang"], "distro": S.get("distro")}, f)
    except OSError:
        pass


# ───────────────────────────── system data ─────────────────────────────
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
def card(content):
    return ft.Container(content, padding=16, border_radius=12, bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST)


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

    buttons = ft.Row([
        ft.Button(t("b_update"), icon=ft.Icons.SYSTEM_UPDATE_ALT, on_click=lambda e: term(PM[pm]["update"])),
        ft.Button(t("b_clean"), icon=ft.Icons.CLEANING_SERVICES, on_click=lambda e: term(PM[pm]["clean"])),
        ft.Button(t("b_check"), icon=ft.Icons.UPDATE, on_click=lambda e: term(PM[pm]["refresh"])),
        ft.Button(t("b_refresh"), icon=ft.Icons.REFRESH, on_click=reload),
    ], wrap=True, spacing=10, run_spacing=10)

    info = [ft.Row([ft.Text(t(k), color=ft.Colors.ON_SURFACE_VARIANT, width=170),
                    ft.Text(v, selectable=True, expand=True)]) for k, v in S["info"]]
    return ft.Column([
        card(ft.Column([
            ft.Text(S["info"][0][1], size=24, weight=ft.FontWeight.BOLD),
            ft.Row([ft.Icon(icon, color=color), ft.Text(txt, size=16, color=color)]),
            buttons], spacing=12)),
        card(ft.Column([ft.Text(t("sysinfo"), size=16, weight=ft.FontWeight.BOLD), *info], spacing=8)),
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

    def build():
        pm, q = S["pm"], S["q_cmds"].lower()
        ctrls = []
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
                ctrls += [ft.Text(t(ck), size=16, weight=ft.FontWeight.BOLD),
                          ft.Row(btns, wrap=True, spacing=8, run_spacing=8)]
        lv.controls = ctrls or [ft.Text(t("no_results"))]

    def fill():
        build()
        PG.update()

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

    def on_q(e):
        S["q_cmds"] = e.control.value
        fill()

    custom = ft.TextField(hint_text=t("custom_ph"), expand=True)

    def run_custom(e):
        if custom.value and custom.value.strip():
            term(custom.value.strip())

    custom.on_submit = run_custom
    build()
    return ft.Column([
        ft.TextField(hint_text=t("search"), prefix_icon=ft.Icons.SEARCH, value=S["q_cmds"], on_change=on_q),
        ft.Row([custom, ft.Button(t("run"), icon=ft.Icons.TERMINAL, on_click=run_custom)]),
        lv], expand=True)


def go_tab(i):
    S.update(tab=i, msg="", confirm=None, danger=None)
    render()


def main_screen():
    tabs = [("tab_home", ft.Icons.HOME), ("tab_apps", ft.Icons.DELETE_SWEEP), ("tab_cmds", ft.Icons.TERMINAL)]
    bar = []
    for i, (k, ic) in enumerate(tabs):
        kw = dict(bgcolor=ft.Colors.PRIMARY, color=ft.Colors.ON_PRIMARY) if S["tab"] == i else {}
        bar.append(ft.Button(t(k), icon=ic, on_click=lambda e, i=i: go_tab(i), **kw))
    head = ft.Row([ft.Text("sudo-click", size=20, weight=ft.FontWeight.BOLD, expand=True),
                   ft.IconButton(icon=ft.Icons.SETTINGS, tooltip=t("settings"),
                                 on_click=lambda e: set_screen("lang"))])
    parts = [head, ft.Row(bar, wrap=True)]
    if S["msg"]:
        parts.append(ft.Text(S["msg"], color=ft.Colors.RED))
    parts.append([home, apps_tab, cmds_tab][S["tab"]]())
    parts.append(ft.Text(f"sudo-click v{VERSION} · by {AUTHOR}", size=12,
                     color=ft.Colors.ON_SURFACE_VARIANT))
    return ft.Column(parts, expand=True, spacing=12)


def set_screen(name):
    S["screen"] = name
    render()


def lang_screen():
    def pick(code):
        S["lang"] = code
        set_screen("distro")
    return ft.Column([
        ft.Text("Choose your language · اختر لغتك", size=22, weight=ft.FontWeight.BOLD),
        ft.Row([ft.Button(name, on_click=lambda e, c=code: pick(c)) for code, name in LANGS],
               wrap=True, spacing=10, run_spacing=10),
    ], spacing=20)


def distro_screen():
    found = detect_distro()

    def pick(key):
        S.update(distro=key, pm=DISTRO_PM[key])
        save_conf()
        start_main()
    btns = []
    for key, name, _ in DISTROS:
        label = f"{name}  ✓ {t('detected')}" if key == found else name
        kw = dict(bgcolor=ft.Colors.PRIMARY, color=ft.Colors.ON_PRIMARY) if key == found else {}
        btns.append(ft.Button(label, on_click=lambda e, k=key: pick(k), **kw))
    return ft.Column([
        ft.Text(t("choose_distro"), size=22, weight=ft.FontWeight.BOLD),
        ft.Text(t("distro_hint"), color=ft.Colors.ON_SURFACE_VARIANT),
        ft.Row(btns, wrap=True, spacing=10, run_spacing=10),
    ], spacing=20)


def render():
    with RL:
        try:
            PG.rtl = S["lang"] == "ar"
        except Exception:
            pass
        PG.clean()
        PG.add({"lang": lang_screen, "distro": distro_screen, "main": main_screen}[S["screen"]]())
        PG.update()


def start_main():
    S.update(screen="main", tab=0, msg="", confirm=None, danger=None, q_apps="", q_cmds="",
             show_all=False, info=sysinfo())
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
    except ValueError:
        conf = {}
    sys_lang = os.environ.get("LANG", "en")[:2]
    S.update(lang=conf.get("lang") if conf.get("lang") in CODES else (sys_lang if sys_lang in CODES else "en"),
             screen="lang", msg="", confirm=None, danger=None, q_apps="", q_cmds="", show_all=False,
             status=None, apps=None, info=[])
    if conf.get("lang") in CODES and conf.get("distro") in DISTRO_PM:
        S.update(distro=conf["distro"], pm=DISTRO_PM[conf["distro"]])
        start_main()
    else:
        render()


if __name__ == "__main__":
    ft.run(main)
