export PATH=$HOME/bin:$HOME/.local/bin:/usr/local/bin:$PATH:~/.local/distrobox/bin

export ZSH="$HOME/.oh-my-zsh"
export VSCODE="/usr/share/code/bin/code"

export XDG_CURRENT_DESKTOP=COSMIC
export QT_QPA_PLATFORM=wayland
export QT_QPA_PLATFORMTHEME=xdgdesktopportal

alias copy="wl-copy"
alias copyfile='f() { wl-copy -t text/uri-list "file://$(realpath "$1")"; }; f'

alias code="$VSCODE"
alias devbox="distrobox enter udev"

eval "$(ssh-agent -s)"
ssh-add ~/.ssh/id_ed25519_github
ssh-add ~/.ssh/id_ed25519_github_nure

ZSH_THEME="my-sunaku"
plugins=(git virtualenv)

source $ZSH/oh-my-zsh.sh

export NVM_DIR="$HOME/.nvm"
[ -s "$NVM_DIR/nvm.sh" ] && \. "$NVM_DIR/nvm.sh"  # This loads nvm
[ -s "$NVM_DIR/bash_completion" ] && \. "$NVM_DIR/bash_completion"  # This loads nvm bash_completion

# bun completions
[ -s "/home/chrum/.bun/_bun" ] && source "/home/chrum/.bun/_bun"

# bun
export BUN_INSTALL="$HOME/.bun"
export PATH="$BUN_INSTALL/bin:$PATH"


# Added by Antigravity CLI installer
export PATH="/home/chrum/.local/bin:$PATH"
