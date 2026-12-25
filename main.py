import sys
import os
import zlib
import hashlib
import time

IDENTITY = "John Doe <john@example.com>"

def read_object(sha):
    path = f".git/objects/{sha[:2]}/{sha[2:]}"
    with open(path, "rb") as f:
        data = zlib.decompress(f.read())

    header, content = data.split(b"\0", 1)
    obj_type, size = header.split(b" ")

    if len(content) != int(size):
        raise RuntimeError(f"Corrupt object {sha}: size mismatch")

    return obj_type.decode(), content

def hash_object(obj_type, content, write=False):
    data = f"{obj_type} {len(content)}\0".encode() + content
    sha1 = hashlib.sha1(data).hexdigest()
    if write:
        path = f".git/objects/{sha1[:2]}/{sha1[2:]}"
        if not os.path.exists(path):
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "wb") as f:
                f.write(zlib.compress(data))
    return sha1
    

def parse_tree(content):
    entries = []
    pos = 0
    while pos < len(content):
        space = content.index(b" ", pos)
        null = content.index(b"\0", space)

        mode = content[pos:space].decode()
        name = content[space + 1:null]
        sha = content[null + 1:null + 21].hex()

        entries.append((mode, name, sha))
        pos = null + 21

    return entries


def ls_tree(sha, name_only=False):
    obj_type, content = read_object(sha)
    if obj_type != "tree":
        raise RuntimeError(f"{sha} is a {obj_type}, not a tree")

    out = sys.stdout.buffer
    for mode, name, entry_sha in parse_tree(content):
        if not name_only:
            entry_type = {"40000": "tree", "160000": "commit"}.get(mode, "blob")
            out.write(f"{mode.zfill(6)} {entry_type} {entry_sha}\t".encode())
        out.write(name + b"\n")

def tree_sort_key(entry):
    mode, name, _ = entry
    return name + b"/" if mode == "40000" else name


def write_tree(directory=b".", is_root=True):
    entries = []
    for item in os.scandir(directory):
        if item.name == b".git":
            continue

        if item.is_symlink():
            mode = "120000"
            sha = hash_object("blob", os.readlink(item.path), write=True)
        elif item.is_dir():
            mode = "40000"
            sha = write_tree(item.path, is_root=False)
            if sha is None:
                continue
        elif item.is_file():
            mode = "100755" if item.stat().st_mode & 0o100 else "100644"
            with open(item.path, "rb") as f:
                sha = hash_object("blob", f.read(), write=True)
        else:
            continue

        entries.append((mode, item.name, sha))

    if not entries and not is_root:
        return None

    entries.sort(key=tree_sort_key)
    content = b"".join(
        mode.encode() + b" " + name + b"\0" + bytes.fromhex(sha)
        for mode, name, sha in entries
    )
    return hash_object("tree", content, write=True)


def commit_tree(tree_sha, parents, message):
    signature = f"{IDENTITY} {int(time.time())} +0000"

    lines = [f"tree {tree_sha}"]
    lines += [f"parent {parent}" for parent in parents]
    lines += [
        f"author {signature}",
        f"committer {signature}",
        "",
        message,
    ]
    content = "\n".join(lines) + "\n"
    return hash_object("commit", content.encode(), write=True)

def main():
    command = sys.argv[1]
    if command == "init":
        os.mkdir(".git")
        os.mkdir(".git/objects")
        os.mkdir(".git/refs")
        with open(".git/HEAD", "w") as f:
            f.write("ref: refs/heads/main\n")
        print("Initialized git directory")
    elif command == "cat-file":
        if len(sys.argv) != 4 or sys.argv[2] != "-p":
            raise RuntimeError("usage: cat-file -p <object>")
        obj_type, content = read_object(sys.argv[3])
        if obj_type == "tree":
            ls_tree(sys.argv[3])
        else:
            sys.stdout.buffer.write(content)
    elif command == "hash-object":
        args = sys.argv[2:]
        write = "-w" in args
        files = [a for a in args if a != "-w"]
        if len(files) != 1:
            raise RuntimeError("usage: hash-object [-w] <file>")
        with open(files[0], "rb") as f:
            content = f.read()
        print(hash_object("blob", content, write))
    elif command == "ls-tree":
        args = sys.argv[2:]
        name_only = "--name-only" in args
        shas = [a for a in args if a != "--name-only"]
        if len(shas) != 1:
            raise RuntimeError("usage: ls-tree [--name-only] <tree>")
        ls_tree(shas[0], name_only)
    elif command == "write-tree":
        print(write_tree())
    elif command == "commit-tree":
        usage = "usage: commit-tree <tree> [-p <parent>]... -m <message>"
        args = sys.argv[2:]
        tree_sha = None
        parents = []
        message = None

        i = 0
        while i < len(args):
            if args[i] in ("-p", "-m"):
                if i + 1 >= len(args):
                    raise RuntimeError(usage)
                if args[i] == "-p":
                    parents.append(args[i + 1])
                else:
                    message = args[i + 1] if message is None else f"{message}\n\n{args[i + 1]}"
                i += 2
            elif tree_sha is None:
                tree_sha = args[i]
                i += 1
            else:
                raise RuntimeError(usage)

        if tree_sha is None or message is None:
            raise RuntimeError(usage)
        print(commit_tree(tree_sha, parents, message))
    else:
        raise RuntimeError(f"Unknown command {command}")


if __name__ == "__main__":
    main()
