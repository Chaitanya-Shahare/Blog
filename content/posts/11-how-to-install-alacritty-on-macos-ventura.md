---
title: "How to Install Alacritty on MacOS Ventura"
date: 2022-11-30T15:34:54+05:30
description: ""
draft: false
subtitle: ""
header_img: "/images/posts/11-how-to-install-alacritty-on-macos-ventura/11-alacritty-cover.png"
images:
- /images/posts/11-how-to-install-alacritty-on-macos-ventura/11-alacritty-opengraph.png
toc: true
tags: ['terminal', 'macos']
categories: ['macos']
series: []
comment: true
---

Alacritty is a modern terminal emulator that comes with sensible defaults, but allows for extensive configuration.

Unlike iterm2 for MacOS, Alacritty doesn't have any kind of GUI for it's configuration.
Everything can be done using a conf file.

## Installing using Homebrew

Use the following brew command in terminal:

```
$ brew install --cask alacritty
```

## Launching Alacritty

- When launching alacritty for the first time, there might be a pop up similar to -

![Alacritty can't be opened pop up screenshot](/images/posts/11-how-to-install-alacritty-on-macos-ventura/alacritty-cant-be-opened.png)

- To fix this you can use the following command:

	```
	$ sudo spctl --master-disable
	```

- Launch Alacritty again

- Followed by the following command

	```
	$ sudo spctl --master-enable
	```

## References

- [Github repo](https://github.com/alacritty/alacritty)

- [allacritty.org](https://alacritty.org)
