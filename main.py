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
        write = "-w" in args
        files = [a for a in args if a != "-w"]
        if len(files) != 1:
            raise RuntimeError("usage: hash-object [-w] <file>")
        with open(files[0], "rb") as f:
            content = f.read()
        print(hash_object("blob", content, write))
    else:
        raise RuntimeError(f"Unknown command {command}")


if __name__ == "__main__":
    main()
