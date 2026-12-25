# Git

A small version of Git written in Python. It reads and writes real Git objects, so the results can be opened with the official `git`.

## Features

* Creates a repository
* Reads and writes blobs, trees and commits
* Supports folders, executable files and symbolic links

## Usage

No packages are needed. The commands work on the `.git` folder of the current directory, so run them from a new folder:

```bash
mkdir /tmp/demo && cd /tmp/demo
python3 /path/to/main.py init
echo "hello" > hello.txt
python3 /path/to/main.py write-tree
```

## Commands

| Command | What it does |
|---|---|
| `init` | creates a `.git` folder |
| `hash-object [-w] <file>` | prints the hash of a file, and saves it with `-w` |
| `cat-file -p <object>` | prints the content of an object |
| `ls-tree [--name-only] <tree>` | lists the files in a tree |
| `write-tree` | saves the current folder as a tree |
| `commit-tree <tree> [-p <parent>] -m <message>` | creates a commit |

## Limitations

* Objects need their full 40-character hash
* There is no staging area: `write-tree` saves every file and ignores `.gitignore`
* Commits use a fixed author, set in `IDENTITY` in `main.py`
