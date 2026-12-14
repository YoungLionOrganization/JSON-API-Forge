#!/usr/bin/env bash
set -euo pipefail

# Both workflows verify the pinned matrix digest before mounting or executing.
archive="archive/qt-installer-framework/4.8.1/$1"
download() {
    curl --proto '=https' --proto-redir '=https' --tlsv1.2 --fail --location \
        --retry 3 --connect-timeout 20 --max-time 300 --output "$2" "$1/$archive"
}

# Qt redirects to regional mirrors. Try one listed mirror on HTTP errors only.
download https://download.qt.io "$2" || {
    status=$?
    if [[ $status != 22 ]]; then exit "$status"; fi
    download https://ftp.fau.de/qtproject "$2"
}
