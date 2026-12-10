#!/bin/sh
# 컨테이너가 시작될 때마다 DB 구조를 최신으로 맞추고 정적 파일을 모은다.
set -e
python manage.py migrate --noinput
python manage.py collectstatic --noinput -v0
exec "$@"
