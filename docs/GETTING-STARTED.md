# GitSkin by hand: the terminal guide

**New here? Follow the [6 steps in the README](../README.md#decorate-your-profile-in-6-steps)
instead.** There, Claude does all of this for you. This page is for people who want to run the
commands themselves, and it has the troubleshooting table.

You never type a password or token into GitSkin. The GitHub CLI (`gh`) handles your login.

## 1. Install and download

Do steps 1 and 2 of the README: install the tools and download GitSkin into your home folder.

## 2. Open a terminal in the GitSkin folder

Every `python -m gitskin …` command on this page only works inside the `levelupgithub` folder:

```
cd ~/levelupgithub
```

On macOS/Linux type `python3` wherever this page says `python`.

## 3. Set up (once)

```
gh auth login
```

Choose **GitHub.com → HTTPS → Login with a web browser**. Next, let GitSkin set your bio and
status, and create the special repo whose README GitHub shows on your profile page:

```
gh auth refresh -s user
```
```
gh repo create <your-username> --public --add-readme
```

Check everything, then collect your public GitHub data into `profile.json`:

```
python -m gitskin check
```
```
python -m gitskin fetch-user
```

Open `profile.json` in a text editor and adjust `role`, `skills`, `about` and `learning`. It stays
on your computer.

## 4. Design a theme

In Claude, with the `levelupgithub` folder open (README step 3):

```
/theme a cozy pixel-art forest with fireflies
```

Claude writes `themes/<name>/theme.json`, draws the banner and builds everything. Open
`themes/<name>/readme-preview.html` to see your profile exactly as GitHub will show it.
Want changes? `/theme-tweak <name> warmer colours and less motion`.

## 5. Publish (and undo)

```
/theme-apply <name>
```

Claude shows exactly what will change and asks first. Your current README, bio and status are
backed up to `backups/`. Changed your mind?

```
/theme-revert
```

That restores the exact previous state in one new commit. For fresh stats every day, ask Claude
to publish with `--live-stats` (adds a small GitHub Action to your profile repo).

## 6. Avatar and repo images

In Claude Code: `/theme-extras <name>`, or in a terminal:

```powershell
python -m gitskin extras themes/<name>
```

Makes a themed avatar and social-preview cards for your projects in `themes/<name>/extras/`.
GitHub doesn't let apps upload these, so `extras/UPLOAD.md` lists the clicks.

## Troubleshooting

| Problem | Fix |
|---|---|
| `/theme` doesn't appear in Claude | The wrong folder is open. Open the `levelupgithub` folder itself (README step 3). |
| `No module named gitskin` | Your terminal is in another folder. Run `cd ~/levelupgithub` first. |
| `gh` / `python` not found | Open a new terminal after installing; on Windows re-run the installer with "Add to PATH". |
| `Scope "user" missing` | `gh auth refresh -s user` (opens your browser). |
| `profile repo not found` | `gh repo create <your-username> --public --add-readme`. |
| Few commits counted | GitHub counts commits on a repo's **default branch** only; private work only if "Include private contributions" is on in your profile settings. |
| Images don't show on GitHub | Run `python -m gitskin validate-svg themes/<name>/assets` and fix what it reports. |
| No PNGs from `extras` | Install Edge, Chrome or Chromium, or open `extras/index.html` and click **Download PNG**. |
