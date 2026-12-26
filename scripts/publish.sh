#!/usr/bin/env bash
# Run only from reviewed main code. Never execute artifacts or compatibility-branch code here.
set -euo pipefail
branch=$1
case "$branch" in
  v1) files=(configs/sr_top500_whitelist_ad_{all,claude,muse,siri2,siri3,telegram}.conf) ;;
  v2) files=(standard.conf lite.conf manifest.json single/{claude,muse,siri2,siri3,telegram}.conf README.md) ;;
  *) exit 2 ;;
esac
if [[ ${2:-} == digest ]]; then
  cd "$3"
  sha256sum "${files[@]}" | sha256sum | cut -d' ' -f1
  exit 0
fi

test "$(git branch --show-current)" = main
test "$(git rev-parse HEAD)" = "$BASE"
stage="$RUNNER_TEMP/validated"
test "$(bash scripts/publish.sh "$branch" digest "$stage")" = "$EXPECTED"
mirror="$RUNNER_TEMP/mirror"
auth=$(printf 'x-access-token:%s' "$TOKEN" | base64 | tr -d '\n')
echo "::add-mask::$auth"
remote_git() {
  git -c "http.https://github.com/.extraheader=AUTHORIZATION: basic $auth" "$@"
}
remote_git fetch --no-tags --depth=1 origin "refs/heads/$branch"
git worktree add --detach "$mirror" FETCH_HEAD
test "$(git -C "$mirror" rev-parse HEAD)" = "$MIRROR_BASE"

copy_file() {
  [[ -f "$1" && -s "$1" && ! -L "$1" && -f "$2" && ! -L "$2" ]]
  install -m 644 "$1" "$2"
}
if [[ "$branch" == v2 ]]; then
  mask='s/(<!--count:[a-z0-9.]+-->)[0-9][0-9,]*/\1/g'
  sed -E "$mask" README.md > "$RUNNER_TEMP/base-readme"
  sed -E "$mask" "$stage/README.md" | cmp "$RUNNER_TEMP/base-readme" -
fi
for f in "${files[@]}"; do
  copy_file "$stage/$f" "$f"
  git add -- "$f"
  if [[ "$f" != README.md ]]; then
    dest=$f
    if [[ "$branch" == v2 ]]; then dest="v2/beta/$f"; fi
    copy_file "$f" "$mirror/$dest"
    git -C "$mirror" add -- "$dest"
  fi
done
if [[ "$branch" == v2 ]]; then
  for f in lists/{all,claude,muse,siri2,siri3,telegram}.list; do
    copy_file "$f" "$mirror/v2/beta/$f"
    git -C "$mirror" add -- "v2/beta/$f"
  done
fi
for tree in . "$mirror"; do
  git -C "$tree" diff --cached --check
  if ! git -C "$tree" diff --cached --quiet; then
    git -C "$tree" -c user.name='github-actions[bot]' -c user.email='41898282+github-actions[bot]@users.noreply.github.com' commit -m "Refresh $branch subscriptions"
  fi
done
# A concurrent update rejects the whole push. No history rewrites.
tip=$(git -C "$mirror" rev-parse HEAD)
remote_git push --atomic origin HEAD:refs/heads/main "$tip:refs/heads/$branch"
echo "Verified main $(git rev-parse HEAD) and $branch $tip" >> "$GITHUB_STEP_SUMMARY"
