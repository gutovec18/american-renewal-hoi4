#!/bin/sh
# Copy the mod into the folder the game loads, keeping the Steam Workshop id.
#
# The Paradox launcher's Workshop upload makes its own descriptor,
#   mod/American Renewal - USA Rework.mod  (path=..., remote_file_id=...)
# and loads the folder its path= names. This script finds that descriptor (any
# .mod in the mod folder whose name= is ours, the Workshop one first) and copies
# usa_rework/ into its folder. The remote_file_id is kept in the source
# descriptor.mod too, so the next upload updates the same Workshop item instead
# of creating a second one.
# Run from the session root:  sh tools/sync_install.sh
set -e
DEST="$HOME/Documents/Paradox Interactive/Hearts of Iron IV/mod"
NAME='name="American Renewal - USA Rework"'
MODFILE=""
for f in "$DEST"/*.mod; do
  grep -qF "$NAME" "$f" 2>/dev/null || continue
  if grep -q '^remote_file_id' "$f"; then MODFILE="$f"; break; fi
  [ -z "$MODFILE" ] && MODFILE="$f"
done
if [ -z "$MODFILE" ]; then   # first install
  MODFILE="$DEST/usa_rework.mod"
  { cat usa_rework/descriptor.mod; echo; echo "path=\"$DEST/usa_rework\""; } > "$MODFILE"
fi
TARGET=$(sed -n 's/^path="\(.*\)"$/\1/p' "$MODFILE")
[ -n "$TARGET" ] || { echo "no path= in $MODFILE"; exit 1; }
ID=$(grep -h '^remote_file_id' "$MODFILE" "$TARGET/descriptor.mod" usa_rework/descriptor.mod 2>/dev/null | head -1 || true)
if [ -n "$ID" ] && ! grep -q '^remote_file_id' usa_rework/descriptor.mod; then
  printf '\n%s\n' "$ID" >> usa_rework/descriptor.mod     # keep it in the source copy from now on
fi
mkdir -p "$TARGET"
rsync -a --delete usa_rework/ "$TARGET/"
VER=$(grep -h '^version=' usa_rework/descriptor.mod | head -1)   # the launcher reads the version from its own descriptor
if [ -n "$VER" ]; then
  if grep -q '^version=' "$MODFILE"; then sed -i '' "s/^version=.*/$VER/" "$MODFILE"; else printf '%s\n' "$VER" | cat - "$MODFILE" > "$MODFILE.tmp" && mv "$MODFILE.tmp" "$MODFILE"; fi
fi
if [ -n "$ID" ] && ! grep -q '^remote_file_id' "$MODFILE"; then
  printf '\n%s\n' "$ID" >> "$MODFILE"
fi
echo "synced to $(basename "$TARGET") via $(basename "$MODFILE")${ID:+ (Workshop: $ID)}"
