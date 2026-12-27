#!/usr/bin/env bash
# 업데이트마다 돌리는 점검: ① 모든 말·카드 그림 ② 무작위 대국 ③ 온라인(로컬 중계 서버 3개, 그중 1개는 먹통) ④ 화면 크기
set -u
cd "$(dirname "$0")"
[ -d node_modules ] || npm install --silent >/dev/null 2>&1
export NODE_PATH="$PWD/node_modules:$(npm root -g)"
fail=0
echo '== 그림';     node art.js    || fail=1
echo '== 화면 크기'; node layout.js || fail=1
echo '== 설정·도감·상태줄'; node ui.js || fail=1
echo '== 카드 조정'; node cards.js || fail=1
echo '== 속삭임';   node murmur.js || fail=1
echo '== 무작위 대국'; node smoke.js  || fail=1
echo '== 온라인';    node online.js || fail=1
[ $fail = 0 ] && echo '모두 통과' || echo '실패 있음'
exit $fail
