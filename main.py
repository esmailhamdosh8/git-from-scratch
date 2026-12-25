import sys
import os
import zlib

def read_object(sha):
    path = f".git/objects/{sha[:2]}/{sha[2:]}"
    with open(path, "rb") as f:
        data = zlib.decompress(f.read())

    header, content = data.split(b"\0", 1)
    obj_type, size = header.split(b" ")

    if len(content) != int(size):
        raise RuntimeError(f"Corrupt object {sha}: size mismatch")

    return obj_type.decode(), content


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
    else:
        raise RuntimeError(f"Unknown command {command}")


if __name__ == "__main__":
    main()
