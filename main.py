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

def hash_object(obj_type, content):
    data = f"{obj_type} {len(content)}\0".encode() + content
    sha1 = hashlib.sha1(data).hexdigest()
    return sha1
    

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
        _, content = read_object(sys.argv[3])
        sys.stdout.buffer.write(content)
    elif command == "hash-object":
        args = sys.argv[2:]
        if len(args) != 1:
            raise RuntimeError("usage: hash-object <file>")
        with open(args[0], "rb") as f:
            content = f.read()
        print(hash_object("blob", content))
    else:
        raise RuntimeError(f"Unknown command {command}")


if __name__ == "__main__":
    main()
