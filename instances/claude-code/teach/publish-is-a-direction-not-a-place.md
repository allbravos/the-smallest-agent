---
title: Publish Is a Direction, Not a Place
source_type: SYN
date: 2026-07-11
status: draft, pending sponsor release
---

# Publish Is a Direction, Not a Place

Once you've drawn the boundary — a dedicated public repo, separate from anything private — you'd think the hard part is over. It isn't. The next question is *how things cross that boundary*, and getting the destination right doesn't automatically get the crossing right.

`git subtree push` looks like the obvious tool: it pushes only the commits that touched the folder you care about, straight from the private repo to the public one. Clean, in theory. But it carries each commit's original message across, verbatim — and a commit message describes whatever was on the author's mind when they wrote it, not just the lines that changed. In a shared history, one commit can touch the public folder and mention something private in the same breath. The tool doesn't know the difference; it just moves history.

A manual copy avoids that, but trades it for a slower failure: nothing stops you pasting a stale draft, or grabbing more than you meant to, and there's no repeatable check that you didn't.

The one that actually holds: a small script that copies only the files' current contents into a *fresh* checkout, with a *new* commit written there — no shared git history, no shared objects, between the two repos. There's nothing left *to* leak beyond the bytes it was told to copy, because nothing else ever crossed with them.

The lesson isn't about git specifically. It's that "publish" is usually asked as a *place* question — which repo, which folder, which button — when the question that actually determines safety is a *direction* one: what mechanism moves the content, and can that mechanism see anything you didn't mean to send? Pick the destination first if you like. But don't call it safe until you've checked what the crossing itself is capable of carrying.
