#!/usr/bin/env python3

import urllib.request
import sys
import time
import base64
import json
import paramiko
from typing import List, Generator
from contextlib import contextmanager
from urllib.parse import urlparse

# все переменные из внешнего файла
from env import *

####################################################################################################
@contextmanager
def OPEN_ROS_SESSION() -> Generator[paramiko.SSHClient, None, None]:
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(
        hostname=ROUTER["hostname"],
        port=ROUTER["port"],
        username=ROUTER["username"],
        password=ROUTER["password"],
        look_for_keys=False,
        allow_agent=False,
        disabled_algorithms={"pubkeys": ["rsa-sha2-512", "rsa-sha2-256"]}
    )
    try:
        yield ssh
    finally:
        ssh.close()

####################################################################################################
def FETCH_SRV_LIST_URL(url: str) -> List[str]:
    with urllib.request.urlopen(url) as resp:
        data = resp.read().decode()
    return [ln.strip() for ln in data.splitlines() if ln.strip()]

####################################################################################################
def REMOVE_EXACT_DUPLICATES(items: List[str]) -> List[str]:
    seen = set()
    out = []
    for ln in items:
        if ln not in seen:
            seen.add(ln)
            out.append(ln)
    print(f"После удаления полных дубликатов: {len(out)}/{len(items)}")
    return out

####################################################################################################
def TRY_BASE64_DECODE(s: str) -> str:
    try:
        return base64.b64decode(s + '=' * (-len(s) % 4)).decode()
    except Exception:
        return ""

####################################################################################################
def CHECK_VALIDATION_VMESS(raw: str) -> bool:
    if not raw.startswith("vmess://"):
        return False
    decoded = TRY_BASE64_DECODE(raw[8:])
    if not decoded:
        return False
    try:
        cfg = json.loads(decoded)
        return (
            isinstance(cfg.get("ps"), str)   and
            isinstance(cfg.get("add"), str)  and
            isinstance(cfg.get("port"), int) and
            isinstance(cfg.get("id"), str)   and
            cfg.get("net") in ("tcp", "ws", "grpc", "h2") and
            str(cfg.get("aid", 0)).isdigit()
        )
    except (ValueError, TypeError):
        return False

####################################################################################################
def CHECK_VALIDATION_VLESS_AND_TROJAN(raw: str) -> bool:
    if not (raw.startswith("vless://") or raw.startswith("trojan://")):
        return False
    try:
        p = urlparse(raw)
        return bool(p.scheme and p.hostname and p.port)
    except Exception:
        return False

####################################################################################################
def FILTER_VALIDATION_ENABLE(proxies: List[str]) -> List[str]:
    good, bad = [], []
    for ln in proxies:
        ln = ln.strip()
        if ln.startswith("vmess://"):
            if CHECK_VALIDATION_VMESS(ln):
                good.append(ln)
            else:
                bad.append(f"VMESS_FAIL: {ln}")
        elif ln.startswith("vless://"):
            if CHECK_VALIDATION_VLESS_AND_TROJAN(ln):
                good.append(ln)
            else:
                bad.append(f"VLESS_FAIL: {ln}")
        elif ln.startswith("trojan://"):
            if CHECK_VALIDATION_VLESS_AND_TROJAN(ln):
                good.append(ln)
            else:
                bad.append(f"TROJAN_FAIL: {ln}")
        else:
            bad.append(f"UNKNOWN_PROTO: {ln}")
    print(f"После валидации осталось: {len(good)}/{len(proxies)}")
    with open(TXT_INVALID_FILE, "w", encoding="utf-8") as fh:
        fh.write("\n".join(bad))
    return good

####################################################################################################
def FILTER_VALIDATION_DISABLE(proxies: List[str]) -> List[str]:
    if SKIP_VALIDATION:
        out = [ln.strip() for ln in proxies if ln.strip()]
        print(f"Валидация отключена. Осталось: '{len(out)}'/'{len(proxies)}'")
        return out
    else:
        return FILTER_VALIDATION_ENABLE(proxies)

####################################################################################################
def SAVE_PROXY_LIST_TO_FILE(proxies: List[str], filename: str) -> None:
    with open(filename, "w", encoding="utf-8") as fh:
        fh.write("\n".join(proxies))
    print(f"Сохранено {len(proxies)} записей в {filename}")

####################################################################################################
def LOAD_PROXY_LIST_FROM_FILE(filename: str) -> List[str]:
    with open(filename, encoding="utf-8") as fh:
        return [ln.strip() for ln in fh if ln.strip()]

####################################################################################################
def REMOVE_OLD_ENV_FROM_MIKROTIK():
    with OPEN_ROS_SESSION() as ssh:
        print(f"Удаляем старые env-переменные списка {MIHOMO_CONTAINER_ENV_LIST_NAME_SRV}...")
        ssh.exec_command(f"/container/envs/remove [find where list={MIHOMO_CONTAINER_ENV_LIST_NAME_SRV}]")
        time.sleep(2)
        print(f"Удаляем старые env-переменные списка {MIHOMO_CONTAINER_ENV_LIST_NAME_SUB}...")
        ssh.exec_command(f"/container/envs/remove [find where list={MIHOMO_CONTAINER_ENV_LIST_NAME_SUB}]")
        time.sleep(2)

####################################################################################################
def ROS_SAFE_STR(s: str) -> str:
    return s.strip().replace("$", "\\$").replace('"', '\\"')

####################################################################################################
def ADD_PROXY_LIST_TO_MIKROTIK(proxies: List[str]) -> List[str]:
    with OPEN_ROS_SESSION() as ssh:
        added = []
        for idx, proxy in enumerate(proxies, 1):
            safe = ROS_SAFE_STR(proxy)
            cmd = f'/container/envs/add list={MIHOMO_CONTAINER_ENV_LIST_NAME_SRV} key=SRV{idx:03d} value="{safe}"'
            stdin, stdout, stderr = ssh.exec_command(cmd)
            rc = stdout.channel.recv_exit_status()
            if rc == 0:
                added.append(proxy)
            else:
                print(f"⚠️  прокси {idx:03d} не добавлен, код={rc}", file=sys.stderr)
            time.sleep(0.01)
        return added

####################################################################################################
def ADD_SUB_LIST_TO_MIKROTIK(urls: List[str]) -> List[str]:
    """Добавляет САМИ URL-ы из SUB_LIST_URL без экранирования"""
    with OPEN_ROS_SESSION() as ssh:
        added = []
        for idx, url in enumerate(urls, 1):
            # НИКАКОГО экранирования – пишем URL как есть
            cmd = f'/container/envs/add list={MIHOMO_CONTAINER_ENV_LIST_NAME_SUB} key=SUB{idx:03d} value="{url}"'
            stdin, stdout, stderr = ssh.exec_command(cmd)
            rc = stdout.channel.recv_exit_status()
            if rc == 0:
                added.append(url)
            else:
                print(f"⚠️  подписка {idx:03d} не добавлена, код={rc}", file=sys.stderr)
            time.sleep(0.01)
        return added

####################################################################################################
def RECREATE_MIHOMO_CONTAINER():
    with OPEN_ROS_SESSION() as ssh:
        print(f"Останавливаем контейнер {MIHOMO_CONTAINER_NAME}…")
        ssh.exec_command(f"/container/stop {MIHOMO_CONTAINER_NAME}")
        time.sleep(2)
        print(f"Удаляем контейнер {MIHOMO_CONTAINER_NAME}…")
        ssh.exec_command(f"/container/remove {MIHOMO_CONTAINER_NAME}")
        time.sleep(1)
        print(f"Создаём контейнер {MIHOMO_CONTAINER_NAME}…")
        ssh.exec_command(
            f"/container/add name={MIHOMO_CONTAINER_NAME} "
            f"remote-image={MIHOMO_CONTAINER_IMAGE} "
            f"interface={MIHOMO_CONTAINER_INTERFACE} "
            f"root-dir={MIHOMO_CONTAINER_ROOT_DIR} "
            f"envlist={MIHOMO_CONTAINER_ENV_LIST_NAME_SRV},{MIHOMO_CONTAINER_ENV_LIST_NAME_SUB} "
            f"dns={MIHOMO_CONTAINER_DNS} start-on-boot=yes logging=yes"
        )
        time.sleep(20)
        print(f"Запускаем контейнер {MIHOMO_CONTAINER_NAME}…")
        ssh.exec_command(f"/container/start {MIHOMO_CONTAINER_NAME}")

####################################################################################################
def SAVE_ROS_SCRIPT(proxies: List[str], filename: str = RSC_IMPORT_FILE) -> None:
    with open(filename, "w", encoding="utf-8") as fh:
        for idx, proxy in enumerate(proxies, 1):
            safe = ROS_SAFE_STR(proxy)
            fh.write(f'/container/envs/add list={MIHOMO_CONTAINER_ENV_LIST_NAME_SRV} key=SRV{idx:03d} value="{safe}"\n')
    print(f"RouterOS-скрипт сохранён в {filename} ({len(proxies)} строк)")

####################################################################################################
def main() -> None:
    # 1. Скачиваем прокси
    raw_proxies: List[str] = []
    for url in SRV_LIST_URL:
        raw_proxies.extend(FETCH_SRV_LIST_URL(url))
    print(f"Скачано {len(raw_proxies)} прокси")

    # 2. Удаляем дубликаты прокси
    raw_proxies = REMOVE_EXACT_DUPLICATES(raw_proxies)

    # 3. Валидация прокси (можно отключить SKIP_VALIDATION=True)
    proxies = FILTER_VALIDATION_DISABLE(raw_proxies)
    SAVE_PROXY_LIST_TO_FILE(proxies, TXT_DOWNLOAD_FILE)

    # 4. БЕРЁМ САМИ URL-ы из SUB_LIST_URL (ничего не скачиваем, не декодируем)
    print(f"Будет добавлено {len(SUB_LIST_URL)} подписок")
    raw_subs = SUB_LIST_URL  # это уже список готовых строк-URL

    # 5. Удаляем старые env из RouterOS
    REMOVE_OLD_ENV_FROM_MIKROTIK()

    # 6. Добавляем прокси и подписки
    to_add = LOAD_PROXY_LIST_FROM_FILE(TXT_DOWNLOAD_FILE)
    added_srv = ADD_PROXY_LIST_TO_MIKROTIK(to_add)
    added_sub = ADD_SUB_LIST_TO_MIKROTIK(raw_subs)
    print(f"Успешно добавлено прокси: {len(added_srv)}, подписок: {len(added_sub)}")

    # 7. Пересоздаём контейнер
    RECREATE_MIHOMO_CONTAINER()

    # 8. Сохраняем успешные прокси
    SAVE_PROXY_LIST_TO_FILE(added_srv, TXT_IMPORT_FILE)
    SAVE_ROS_SCRIPT(added_srv)

if __name__ == "__main__":
    main()