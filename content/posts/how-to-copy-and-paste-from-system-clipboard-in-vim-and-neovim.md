---
title: "How to Copy and Paste From System Clipboard in Vim and Neovim"
date: 2023-08-03T20:48:58+05:30
description: "Effortless Copy-Paste Between Vim and System Clipboard: Boost Your Productivity!"
draft: false
subtitle: ""
header_img: "/images/posts/ascii-art/banner.png"
images:
  - /images/posts/ascii-art/opengraph.png
toc: true
tags: ["neovim", "vim"]
categories: ["neovim", "vim"]
series: []
comment: true
---

## Command

To copy and paste from the system clipboard in Vim and Neovim, you can use the following command:

### Vimscript (for Vim and Neovim with `init.vim`)

```vim
set clipboard=unnamedplus
```

Add this line to your `~/.vimrc` for **Vim** or `~/.config/nvim/init.vim` for **Neovim** to make it permanent:

```vim
set clipboard=unnamedplus
```

### Lua (for Neovim with `init.lua`)

If you're using Neovim with `init.lua`, add the following line to enable system clipboard access:

```lua
vim.opt.clipboard = "unnamedplus"
```

This will ensure that Vim/Neovim uses the system clipboard for all yank, delete, change, and put operations.

## Usage

- Copied text from your system clipboard can be pasted in Vim or Neovim using the `p` or `P` commands.
- Text copied from Vim or Neovim using the `y` command can be pasted in any other application using `Ctrl + V` (or `Cmd + V` on macOS).
