#!/usr/bin/env bash
set -euo pipefail

# Both workflows verify the pinned matrix digest before mounting or executing.
archive="archive/qt-installer-framework/4.8.1/$1"
download() {
    curl --proto '=https' --proto-redir '=https' --tlsv1.2 --fail --location \
        --retry 3 --connect-timeout 20 --max-time 300 --output "$2" "$1/$archive"
}

# Regional mirrors can return HTTP 404 even for a published package.
# Preserve TLS and transport failures instead of switching hosts.
for host in https://download.qt.io https://ftp.fau.de/qtproject https://mirrors.dotsrc.org/qtproject; do
    if download "$host" "$2"; then
        exit 0
    else
        status=$?
        if [[ $status != 22 ]]; then exit "$status"; fi
    fi
done
exit 22
