#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export XDG_CONFIG_HOME="${XDG_CONFIG_HOME:-$PWD/data/podman-config}"
export XDG_DATA_HOME="${XDG_DATA_HOME:-$PWD/data/podman-data}"
case "${1:-}" in
 start)
  : "${NEO4J_PASSWORD:?Set NEO4J_PASSWORD in your shell; do not commit it}"
  export NEO4J_AUTH="neo4j/${NEO4J_PASSWORD}"
  podman info --format json >/dev/null
  podman volume create replicai-neo4j-data >/dev/null
  podman run -d --name replicai-neo4j --restart unless-stopped --memory 2g --cpus 2 \
    -p 127.0.0.1:7474:7474 -p 127.0.0.1:7687:7687 \
    --env NEO4J_AUTH --volume replicai-neo4j-data:/data \
    docker.io/library/neo4j:2026.10.1
  ;;
 stop) podman stop replicai-neo4j ;;
 health) podman ps --filter name=replicai-neo4j; podman logs --tail 30 replicai-neo4j ;;
 restart) podman start replicai-neo4j ;;
 *) echo 'Usage: neo4j_podman.sh start|stop|health|restart' >&2; exit 2 ;;
esac
