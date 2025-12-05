## Скрипт импорта адресов подписок и standalone-серверов в MIHOMO контейнер на MIKROTIK

### Действия данного скрипта:
 1. Скачивает списки подписок и серверов из списка
 2. Проверяет на дубликаты адресов серверов
 3. Декодирует Base64 адреса серверов
 4. Валидирует адреса серверов по типам - vless,vmess,trojan (Валидацию можно выключить)
 5. Создает листы для импорта
 6. По SSH (логин/пароль) подключается к роутеру MIKROTIK
 7. Удаляет все ENV-переменные MIHOMO (SRV и SUB) из MIKROTIK
 8. Добавляет новые переменные MIHOMO (SRV и SUB) в MIKROTIK
 9. Пересоздает контейнер MIHOMO

### Переменные скрипта
Название | Пример значения | Описание
:---: | :---: | :---:
`ROUTER` | - | Блок ENV для подключения к роутеру 
`hostname` | `192.168.0.1` или `mikrotik.home` | ШЗ-адрес или доменное имя роутера
`port` | `22` | Порт SSH сервера MIKROTIK
`username` | `admin` | Имя пользователя MIKROTIK
`password` | `admin` | Пароль пользователя MIKROTIK
`SRV_LIST_URL` | `"http://example.com/servers-01.txt"`,<br>`"http://example.ru/servers-02.txt"` | Список адресов для standalone-серверов. Указываются в кавычках, строки разделены запятыми. Валидируются
`SUB_LIST_URL` | `"http://example.com/sub-list1"`,<br>`"http://example.ru/servers-02.txt"` | Список адресов подписок. Указываются в кавычках, строки разделены запятыми. Можно формировать в подписку список standalone-серверов. Не валидируются.
`TXT_DOWNLOAD_FILE` | `proxy-all.txt` | Сюда скачиваются все списки standalone-серверов
`TXT_IMPORT_FILE` | `proxy-import.txt` | Сюда добавляется список standalone-серверов который будет импортирован
`TXT_INVALID_FILE` | `proxy-invalid.txt` | Сюда добавляется список standalone-серверов который не прошел валидацию
`RSC_IMPORT_FILE` | `proxy-import.rsc` | Сюда добавляется список standalone-серверов который будет импортирован в формате импорта MIKROTIK
`MIHOMO_CONTAINER_NAME` | `DOCKER-MIHOMO-NAME` | Название контейнера MIHOMO на MIKROTIK
`MIHOMO_CONTAINER_IMAGE` | `wiktorbgu/mihomo-mikrotik:latest` | Название контейнера MIHOMO
`MIHOMO_CONTAINER_INTERFACE` | `DOCKER-MIHOMO-INTERFACE` | Сетевой интерфейс контейнера MIHOMO на MIKROTIK
`MIHOMO_CONTAINER_MOUNT` | `DOCKER-MIHOMO-MOUNT` | Если есть подсовываемая директория в контейнер MIHOMO на MIKROTIK, то это ее переменная. В данном случае она не удаляется при перераскатке контейнера
`MIHOMO_CONTAINER_ROOT_DIR` | `usb1/DOCKER/MIHOMO-ROOT` | Корневая директория контейнера MIHOMO на MIKROTIK
`MIHOMO_CONTAINER_DNS` | `77.88.8.88,77.88.8.2` | ДНС адреса, которые использует контейнера MIHOMO на MIKROTIK
`MIHOMO_CONTAINER_ENV_LIST_NAME_SRV` | `DOCKER-MIHOMO-SRV` | Название листа standalone-серверов
`MIHOMO_CONTAINER_ENV_LIST_NAME_SUB` | `DOCKER-MIHOMO-SUB` | Название листа подписок
`SKIP_VALIDATION` | `false` | Включение/отключение валидации.<br> `false` - валидация включена <br> `true` - валидация выключена

### Запуск скрипта
1. Установить зависимости
```
pip3 install -r requirements.txt --break-system-packages
```
2. Запустить скрипт
```
python3 main.py
```
