##### Данные для авторизации на роутере #####
ROUTER = {
    "hostname": "192.168.0.1",
    # "hostname": "mikrotik.home",
    "port": 22,
    "username": "admin",
    "password": "admin"
}

##### Списки одиночных серверов #####
SRV_LIST_URL = [
    # "https://raw.githubusercontent.com/sakha1370/OpenRay/refs/heads/main/output/main_top100_checked.txt",
    "https://raw.githubusercontent.com/sakha1370/OpenRay/refs/heads/main/output/all_valid_proxies.txt",
    # "https://raw.githubusercontent.com/sakha1370/OpenRay/refs/heads/main/output/kind/trojan.txt",
    # "https://raw.githubusercontent.com/sakha1370/OpenRay/refs/heads/main/output/kind/vless.txt",
    # "https://raw.githubusercontent.com/sakha1370/OpenRay/refs/heads/main/output/kind/vmess.txt",
]

##### Списки подписок без проверок #####
SUB_LIST_URL = [
    "https://raw.githubusercontent.com/sakha1370/OpenRay/refs/heads/main/output/all_valid_proxies.txt",
]

##### Файлы для листов #####
TXT_DOWNLOAD_FILE = "proxy-all.txt"
TXT_IMPORT_FILE = "proxy-import.txt"
TXT_INVALID_FILE = "proxy-invalid.txt"
RSC_IMPORT_FILE = "proxy-import.rsc"

##### Переменные для контейнера MIHOMO #####
MIHOMO_CONTAINER_NAME = "DOCKER-MIHOMO-NAME"
MIHOMO_CONTAINER_IMAGE = "wiktorbgu/mihomo-mikrotik:latest"
MIHOMO_CONTAINER_INTERFACE = "DOCKER-MIHOMO-INTERFACE"
MIHOMO_CONTAINER_MOUNT = "DOCKER-MIHOMO-MOUNT"
MIHOMO_CONTAINER_ROOT_DIR = "usb1/DOCKER/MIHOMO-ROOT"
MIHOMO_CONTAINER_DNS = "77.88.8.88,77.88.8.2"
MIHOMO_CONTAINER_ENV_LIST_NAME_SRV = "DOCKER-MIHOMO-SRV"
MIHOMO_CONTAINER_ENV_LIST_NAME_SUB = "DOCKER-MIHOMO-SUB"

##### Отключение валидации #####
SKIP_VALIDATION = False
