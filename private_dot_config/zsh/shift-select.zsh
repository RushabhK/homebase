# Select text on the command line with the keyboard, like in Warp.
#
#   shift + left/right         select by character
#   option + shift + left/right  select by word
#   cmd + c / cmd + x            copy / cut the selection
#
# While text is selected, typing or pasting replaces it, backspace deletes it,
# left/right jump to its edge, and any other key deselects and works as usual.
#
# iTerm sends cmd + c and cmd + x as ctrl + shift + F9 and F10, because a
# terminal has no codes for them that every program passes on.
#
# A separate keymap is active during a selection, so normal keys are untouched.

_shift_select_move() {
  if (( ! REGION_ACTIVE )); then
    MARK=$CURSOR
    REGION_ACTIVE=1
    zle -K shift-select
  fi
  zle $1
}
_shift_select_left()       { _shift_select_move backward-char }
_shift_select_right()      { _shift_select_move forward-char }
_shift_select_word_left()  { _shift_select_move backward-word }
_shift_select_word_right() { _shift_select_move emacs-forward-word }

_shift_select_end() {
  REGION_ACTIVE=0
  zle -K main
}

_shift_select_delete() {
  local start=$(( MARK < CURSOR ? MARK : CURSOR ))
  local end=$(( MARK < CURSOR ? CURSOR : MARK ))
  _shift_select_end
  BUFFER="${BUFFER[1,start]}${BUFFER[end+1,-1]}"
  CURSOR=$start
}

# clipcopy comes from oh-my-zsh.
_shift_select_copy() {
  local start=$(( MARK < CURSOR ? MARK : CURSOR ))
  local end=$(( MARK < CURSOR ? CURSOR : MARK ))
  print -rn -- "${BUFFER[start+1,end]}" | clipcopy
}
_shift_select_cut() { _shift_select_copy && _shift_select_delete }
_shift_select_ignore() { }

# Push the key back so the main keymap handles it.
_shift_select_replace() { _shift_select_delete; zle -U -- "$KEYS" }
_shift_select_cancel()  { _shift_select_end; zle -U -- "$KEYS" }

_shift_select_to_start() { (( CURSOR > MARK )) && CURSOR=$MARK; _shift_select_end }
_shift_select_to_end()   { (( CURSOR < MARK )) && CURSOR=$MARK; _shift_select_end }

() {
  local name keymap
  for name in left right word_left word_right delete copy cut ignore replace cancel to_start to_end; do
    zle -N _shift_select_$name
  done

  bindkey -N shift-select
  bindkey -M shift-select -R '^@'-'^?' _shift_select_cancel
  bindkey -M shift-select -R ' '-'~' _shift_select_replace
  bindkey -M shift-select -R '\M-^@'-'\M-^?' _shift_select_replace
  bindkey -M shift-select '^[[200~' _shift_select_replace   # paste

  # backspace, forward delete, option + backspace
  for name in '^?' '^H' '^D' '^[[3~' '^[^?'; do
    bindkey -M shift-select "$name" _shift_select_delete
  done
  bindkey -M shift-select '^[[D' _shift_select_to_start
  bindkey -M shift-select '^[OD' _shift_select_to_start
  bindkey -M shift-select '^[[C' _shift_select_to_end
  bindkey -M shift-select '^[OC' _shift_select_to_end

  bindkey -M shift-select '^[[20;6~' _shift_select_copy
  bindkey -M shift-select '^[[21;6~' _shift_select_cut
  # Nothing selected: do nothing, rather than type the code
  bindkey -M main '^[[20;6~' _shift_select_ignore
  bindkey -M main '^[[21;6~' _shift_select_ignore

  for keymap in main shift-select; do
    bindkey -M $keymap '^[[1;2D' _shift_select_left
    bindkey -M $keymap '^[[1;2C' _shift_select_right
    bindkey -M $keymap '^[[1;4D' _shift_select_word_left
    bindkey -M $keymap '^[[1;4C' _shift_select_word_right
    # Some terminals report option as meta
    bindkey -M $keymap '^[[1;10D' _shift_select_word_left
    bindkey -M $keymap '^[[1;10C' _shift_select_word_right
  done
}
