#!/bin/bash
# Run the checks before a push: the simulated learner, then phone screenshots in a real browser.
# The local web server (with Range requests, which the map tiles need) lives only as long as this run,
# so it can't have stopped between runs. Usage: tests/run.sh [test ...]   (default: all below)
# Screenshots go to tests/out/<test>/; each test's output to tests/out/<test>.txt.
cd "$(dirname "$0")" || exit 1
[ -d node_modules/http-server ] && [ -d node_modules/jsdom ] || npm i --no-save --silent http-server jsdom@24 @maplibre/maplibre-gl-style-spec@20 >/dev/null
mkdir -p out
if ! curl -s -o /dev/null http://localhost:8765/; then
  node node_modules/http-server/bin/http-server ../app -p 8765 -s -c-1 >/dev/null 2>&1 &
  SRV=$!; trap 'kill $SRV 2>/dev/null' EXIT
  for _ in $(seq 40); do curl -s -o /dev/null http://localhost:8765/ && break; sleep 0.5; done
fi
tests=("$@"); [ ${#tests[@]} -eq 0 ] && tests=(sim shots shots6 shots_rewards shots_games shots_home2 sync)
fail=0
for t in "${tests[@]}"; do
  case $t in
    sim|sync) timeout 600 node "$t.js" > "out/$t.txt" 2>&1 ;;
    shots|shots6|shots_looks) timeout 600 node "$t.js" http://localhost:8765/ "out/$t" > "out/$t.txt" 2>&1 ;;
    *) timeout 600 node "$t.js" "out/$t" > "out/$t.txt" 2>&1 ;;
  esac
  code=$?
  # a crash prints no FAIL line, so the exit code and the last line both count
  bad=$(grep -c 'FAIL' "out/$t.txt"); errs=$(grep -E "^errs|^errors" "out/$t.txt" | grep -v '\[\]' | head -1)
  if [ $code -ne 0 ] || [ "$bad" != 0 ] || [ -n "$errs" ]; then fail=1; echo "FAIL $t (exit $code, $bad FAIL lines) $errs"; tail -3 "out/$t.txt"; else echo "ok   $t: $(tail -1 "out/$t.txt" | cut -c1-100)"; fi
done
exit $fail
