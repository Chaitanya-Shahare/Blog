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

To copy and paste from system clipboard in Vim and Neovim, you can use the following command:

```vim
set clipboard=unnamedplus
```

You can write in the `~/.vimrc` for **Vim** or `~/.config/nvim/init.vim` for **Neovim** file to make it permanent.

```vim
set clipboard=unnamedplus
```

## Usage

- Copied text on your system clipboard can be pasted in Vim or Neovim using `p` or `P` command.
- Text can be copied from Vim or Neovim using `y` command and pasted in any other application with `ctrl + v` or `cmd + v`.
