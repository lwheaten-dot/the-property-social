# The Property Social - publish steps (only when Latoya says go)

Private preview first. Nothing here is public until these steps are done.

1. Connect GitHub to Muse, or create a public repository on GitHub
   (suggested name: the-property-social). Confirm the exact GitHub username;
   "lwheaten-dot" was given but looks incomplete.
2. Upload at the top level of the repository, not inside a folder:
   index.html, manifest.webmanifest, sw.js, icon-192.png, icon-512.png,
   icon-180.png, latoya.jpg, .nojekyll, and the whole kit folder.
   The main file must be named exactly index.html.
3. In the repository go to Settings, then Pages. Under Build and deployment
   set Source to "Deploy from a branch", Branch to main, folder to / (root),
   then Save.
4. After 1 to 3 minutes the app is at
   https://YOUR-USERNAME.github.io/REPO-NAME/
   Open it on your phone in Safari, tap Share, then Add to Home Screen.
5. Weekly refresh: follow kit/agent_brief.md, then run
   python3 kit/build.py research/events.json
   and commit index.html, kit/sources.json and kit/meta.json to main.
   Bump the CACHE version in sw.js if phones keep showing an old copy.
