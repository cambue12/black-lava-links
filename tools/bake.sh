. ../bv/bin/activate; printf '%s\n' "$@" | xargs -P2 -I{} sh -c 'python tools/moves.py {} 2>&1 | tail -3'
