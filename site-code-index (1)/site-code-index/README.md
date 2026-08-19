# Site Backend Index

Type a website's domain, instantly see where its backend code lives — no more digging through folders by hand.

## How it works

Every site you manage gets one entry in `manifest.yaml`, with one of three types:

- **local**  — the code is stored right here, in `sites/<domain>/`
- **repo**   — the code lives in its own separate Git repository elsewhere
- **server** — the code currently only exists on the hosting server (no local/Git copy yet)

`show.py` reads the manifest and does the right thing for whichever type it finds.

## Setup

```bash
pip install -r requirements.txt
```

## Usage

```bash
python show.py example.com          # print the file tree for example.com
python show.py example.com --open   # open the folder in VS Code / File Explorer
python show.py --list               # list every site you've added
```

On Windows you can also just run:

```
show.bat example.com
```

## Adding a site

Open `manifest.yaml` and add an entry — three worked examples (one per type) are already in there as comments.

If a site's code is only sitting on your web host right now, add a `server` entry. `show.py` will print the exact command to pull it down into `sites/<domain>/` so it's finally version-controlled instead of living only on the server.

## Putting this on GitHub

This folder is already a git repo with one commit. To push it:

```bash
git remote add origin https://github.com/<your-username>/<repo-name>.git
git branch -M main
git push -u origin main
```

**Make the repo private.** This will hold pointers to — or copies of — your backend code, so it shouldn't be public.

## A note on secrets

`.gitignore` already excludes `.env` files, `.pem`/`.key` files, and common credential filenames. Still, double-check before your first push. Committed API keys and DB passwords are one of the most common real-world breach causes, and once something's pushed to GitHub it should be treated as compromised even after you delete it — rotate the credential, don't just remove the file.
