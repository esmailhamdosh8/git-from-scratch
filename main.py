import sys
import os
import zlib
import hashlib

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
    else:
        raise RuntimeError(f"Unknown command {command}")


if __name__ == "__main__":
    main()
