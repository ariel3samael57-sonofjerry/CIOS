#!/bin/sh
retry_resume() {
  url="$1"; out="$2"; att=0
  while [ $att -lt 3 ]; do
    curl -C - -f -L "$url" -o "$out" && return 0
    att=$((att+1)); sleep $((att*2))
  done; return 1
}
test_stall_recover() {
  echo "sim: stall then resume" > /tmp/dl.log
  retry_resume "file:///tmp/model.gguf.part" "/tmp/model.gguf" && echo pass || echo fail
}
