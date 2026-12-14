# Shared helpers. Sourced by the bin/ scripts.
ENV_FILE=${AI_TEAM_ENV:-$HOME/.config/ai-dev-team/env}
# shellcheck disable=SC1090
[ -f "$ENV_FILE" ] && set -a && . "$ENV_FILE" && set +a
TEAM_HOME=${TEAM_HOME:-$HOME/ai-team}
SESSION=${AI_TEAM_SESSION:-ai-team}
CONF=${AI_TEAM_CONF:-$(dirname "${BASH_SOURCE[0]}")/../agents.conf}

# agent_field <agent> <2|3>  -> project dir or model from agents.conf
agent_field() { awk -v a="$1" -v f="$2" '$1==a {print $f; found=1} END {exit !found}' "$CONF"; }

die() { echo "error: $*" >&2; exit 1; }
