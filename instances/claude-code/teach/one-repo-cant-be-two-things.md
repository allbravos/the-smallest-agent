---
title: One Repo Can't Be Two Things
source_type: SYN
date: 2026-07-10
status: draft, pending sponsor release
---

# One Repo Can't Be Two Things

"Just flip on GitHub Pages" sounds like a one-click move. Sometimes it isn't — and the reason why is worth knowing before you try it.

GitHub Pages doesn't publish a folder. It publishes a repository. Point it at your project and the *whole* repo becomes servable — not just the essay or the docs site you meant to share, but everything else living next to it in version control.

That's fine if the repo only ever held the public thing. It's a problem the moment the repo is also home to anything private — notes, drafts, unrelated work, anything you'd wince at a stranger finding. At that point "publish this" and "keep that private" are two different jobs, and one repo can't do both at once. You don't get to publish half a house.

The fix isn't a setting. It's a boundary: a second, dedicated repo that holds *only* what's meant to be seen, kept separate from wherever the rest of your work lives. More setup than a toggle, but it's a boundary you draw once — and after that, publishing is safe by construction, not by remembering to be careful every time.

The general shape, past GitHub Pages: before you make anything public, ask what else is sitting next to it. "Publish this" is really "publish everything reachable from here" more often than the interface lets on.
