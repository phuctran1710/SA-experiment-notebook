# GitHub Setup (Windows 11 + VS Code)

## Step 0 - Check Git
In VS Code open **Terminal > New Terminal** and type:
```powershell
git --version
```
If you get an error, install Git from https://git-scm.com/download/win and restart VS Code.

First time only, tell Git who you are (use the email of your GitHub account):
```powershell
git config --global user.name "Phuc"
git config --global user.email "your-email@example.com"
```

## Step 1 - Create an empty repo on GitHub
1. Go to https://github.com/new
2. Repository name: `SA-experiment-notebook`
3. Choose **Private**
4. Do **not** add a README, .gitignore or license (the repo must be empty)
5. Click **Create repository** and copy the link `https://github.com/phuctran1710/SA-experiment-notebook.git`

## Step 2 - Open the project folder
VS Code: **File > Open Folder** and choose `week 14\project-b`. Open a new terminal.

## Step 3 - First commit and push
```powershell
git init -b main
git add .
git commit -m "chore: repo skeleton and Part A design (UC-01, saving and loading)"
git remote add origin https://github.com/phuctran1710/SA-experiment-notebook.git
git push -u origin main
```
On the first push a GitHub login window opens. Log in with your browser.

| Command | What it does |
|---|---|
| `git init -b main` | Turns the folder into a Git repo with a main branch called `main` |
| `git add .` | Picks all files for the next snapshot |
| `git commit -m "..."` | Saves a snapshot with a message |
| `git remote add origin <link>` | Tells Git where the GitHub repo is |
| `git push -u origin main` | Uploads the history to GitHub |

## Step 4 - Invite the team
On GitHub: **Settings > Collaborators > Add people**. Add the 5 members.

## Step 5 - Protect the main branch (recommended)
**Settings > Rules > Rulesets > New branch ruleset**: target `main`, turn on
*Require a pull request before merging*. Now nobody can push straight into `main`.

## How each member works (send this on Line)
```powershell
git clone https://github.com/phuctran1710/SA-experiment-notebook.git
cd SA-experiment-notebook
git checkout -b part-b          # use your own part
# ... edit files ...
git add .
git commit -m "design: add UC-02"
git push -u origin part-b
```
Then on GitHub click **Compare & pull request** so Duy can review and merge.

## Tags (Duy only, at each milestone)
```powershell
git checkout main
git pull
git tag m2-design-freeze
git push origin m2-design-freeze
```

## Viewing the UML diagrams
Install the VS Code extension **PlantUML** (by jebbs). Open a `.puml` file and press `Alt+D` to preview.
(The preview needs Java, or set the extension to use the online PlantUML server.)
