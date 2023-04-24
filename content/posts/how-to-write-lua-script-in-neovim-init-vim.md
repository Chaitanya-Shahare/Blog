---
title: "How to write Lua Script in Neovim init.vim"
date: 2023-04-24T13:44:25+05:30
description: ""
draft: false
subtitle: ""
header_img: "/black-background.jpg"
images:
- default_opengraph.png
toc: true
tags: ["vim"]
categories: ["utility"]
series: []
comment: true
---

## lua in `init.vim`

To include lua script in neovim's `init.vim`, 
enclose it in `lua << EOF` & `EOF`

For example;

```vim
lua << EOF
	vim.opt.termguicolors = true

	vim.opt.colorcolumn = "80"
EOF
```
