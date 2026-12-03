---
title: "How to Make Neovim Background Transparent (Lua and Vimscript)"
date: 2023-02-18T15:40:21+05:30
description: "Four highlight lines make the Vim or Neovim background transparent so your terminal background shows through. Copy-paste code for init.lua and init.vim."
draft: false
subtitle: ""
header_img: "/images/posts/20/cover.png"
images:
- /images/posts/20/opengraph.png
toc: true
tags: ["neovim", "vim"]
categories: []
series: []
comment: true
---


Add the following lines to your `.vimrc` for **Vim** and `init.vim` for **Neovim**:

### Vimscript (for Vim and Neovim with `init.vim`)

```vim
highlight Normal guibg=none
highlight NonText guibg=none
highlight Normal ctermbg=none
highlight NonText ctermbg=none
```

### Lua (for Neovim with `init.lua`)

```lua
vim.cmd [[
  highlight Normal guibg=none
  highlight NonText guibg=none
  highlight Normal ctermbg=none
  highlight NonText ctermbg=none
]]
```

This should make your Vim / Neovim background transparent.

<iframe src="https://chaitanyashahare.substack.com/embed" width="480" height="320" style="border:1px solid #EEE; background:white;" frameborder="0" scrolling="no"></iframe>
