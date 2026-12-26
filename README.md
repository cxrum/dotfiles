# Arch Linux Dotfiles

## 1. Install Oh My Zsh First

```bash
sh -c "$(curl -fsSL [https://raw.githubusercontent.com/ohmyzsh/ohmyzsh/master/tools/install.sh](https://raw.githubusercontent.com/ohmyzsh/ohmyzsh/master/tools/install.sh))" "" --unattended
```

## 2. Link Configs with GNU Stow

Preview the symlinks first without modifying files:

```bash
stow -n -v -d ~/.dotfiles -t ~ --no-folding --ignore='__pycache__' environment fuzzel kitty oh-my-zsh sway
```

Apply the symlinks `~/.config` or `~/.oh-my-zsh` do not write into this repo:

```bash
stow -d ~/.dotfiles -t ~ --no-folding --ignore='__pycache__' environment fuzzel kitty oh-my-zsh sway
```

```bash
mv ~/.zshrc ~/.zshrc.bak
ln -s ~/.dotfiles/.zshrc ~/.zshrc
```

## 3. Post-Install Setup

```bash
chmod +x ~/.config/sway/scripts/sway-ws.py
```

```bash
chsh -s /usr/bin/zsh
```

Enable PipeWire and WirePlumber for your user session:

```bash
systemctl --user enable --now pipewire.service wireplumber.service
```
