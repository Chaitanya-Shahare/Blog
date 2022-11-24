---
title: "How to Add an Alias in Macos Terminal"
date: 2022-11-24T18:36:29+05:30
description: "Adding an alias to the zsh shell in MacOS"
draft: false
subtitle: ""
header_img: "https://coolbackgrounds.io/images/backgrounds/black/pure-black-background-f82588d3.jpg"
images:
- default_opengraph.png
toc: true
tags: ["zsh"]
categories: ["coding"]
series: []
comment: true
---

Zsh is the default MacOS Shell.
So to add an alias, we need to make changes to the zsh config file that is `.zshrc`.

## Open .zshrc

.zshrc is typically present in the home folder `~/.zshrc`

## Adding alias

Add the alias to the `.zshrc` in the following syntax

```
alias aliasName="command"
```

## Source .zshrc

After saving, source `.zshrc` using the following command in the Terminal

```
$ source ~/.zshrc
```

