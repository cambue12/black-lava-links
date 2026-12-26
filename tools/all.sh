. ../bv/bin/activate; printf '%s\n' "$@" | xargs -P2 -I{} sh -c 'python tools/build.py {} > /tmp/b_{}.log 2>&1 || true; tail -2 /tmp/b_{}.log'
