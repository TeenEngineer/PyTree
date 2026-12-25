from pathlib import Path
import argparse, datetime
import os
import stat

def safe_stat(path):
    try:
        return path.stat()
    except OSError:
        return None


def safe_is_file(path):
    info = safe_stat(path)
    return info is not None and stat.S_ISREG(info.st_mode)


def safe_is_dir(path):
    info = safe_stat(path)
    return info is not None and stat.S_ISDIR(info.st_mode)

def is_empty_dir(dir):
    try:
        with os.scandir(dir) as entries:
            return next(entries, None) is None
    except OSError:
        return False

def get_folder_size(directory):
    size = 0

    for root, dirs, filenames in os.walk(
        directory,
        onerror=lambda error: None,
        followlinks=False
    ):
        dirs[:] = [
            d for d in dirs
            if not os.path.islink(os.path.join(root, d))
        ]

        for filename in filenames:
            filepath = os.path.join(root, filename)

            try:
                size += os.stat(
                    filepath,
                    follow_symlinks=False
                ).st_size
            except OSError:
                continue

    return size

parser = argparse.ArgumentParser(
    prog="pytree",
    description="A directory tree visualizer"
)
parser.add_argument("path", default=".", nargs="?", help="The path of the directory")
parser.add_argument("-a","--advice", help="Show recommended files for deletion", action="store_true")
parser.add_argument("-s","--size", help="Show the sizes of the files", action="store_true")
parser.add_argument("--dirs-only", help="Only show directories", action="store_true")
parser.add_argument("--files-only", help="Only show files", action="store_true")
parser.add_argument("-e","--empty", help="Show empty directories", action="store_true")
parser.add_argument("-m","--modified", help="Show the last modified date", action="store_true")

args = parser.parse_args()

if args.dirs_only and args.files_only:
    parser.error("--dirs-only and --files-only cannot be used together")

directory = Path(args.path)
if os.isatty(1):
    RED = "\033[31m"
    YELLOW = "\033[93m"
    BLUE = "\033[34m"
    GREEN = "\033[32m"
    RESET = "\033[0m"
else:
    RED = YELLOW = BLUE = GREEN = RESET = ""

def format_size(size):
    units = ["B", "KB", "MB", "GB", "TB"]
    for unit in units:
        if size < 1024:
            return f"{size:.2f} {unit}"
        size /= 1024
    return f"{size:.2f} PB"

if not directory.exists():
    parser.error(f"Path does not exist: {directory}")

if not directory.is_dir():
    parser.error(f"Path is not a directory: {directory}")

try:
    all_items = list(directory.iterdir())
except OSError as error:
    parser.error(f"Cannot access directory: {error}")

if args.dirs_only:
    items = [item for item in all_items if safe_is_dir(item)]

elif args.files_only:
    items = [item for item in all_items if safe_is_file(item)]

else:
    items = all_items

items.sort(key=lambda item: (
    not safe_is_dir(item),
    item.name.lower()
))

print(directory.resolve().name)

files = []

for index, item in enumerate(items):
    is_last = index == len(items) - 1

    info = safe_stat(item)

    if info is None:
        print(
            "└──" if is_last else "├──",
            YELLOW,
            item,
            "[Access denied / unavailable]",
            RESET
        )
        continue

    color = None
    size_color = None

    mTime = datetime.datetime.fromtimestamp(
        info.st_mtime
    ).strftime("%Y-%m-%d %H:%M:%S")

    if not args.modified:
        mTime = ""

    if safe_is_file(item):
        color = BLUE
        size = info.st_size

    elif safe_is_dir(item):
        color = GREEN
        size = get_folder_size(item) if args.size or args.advice else 0

    else:
        color = RESET
        size = 0

    if size >= 1073741824:
        size_color = RED
    elif size >= 536870912:
        size_color = YELLOW
    else:
        size_color = GREEN
    if not is_last:
        print("├──",color,item,size_color,f"[{format_size(size)}]",RESET,mTime) if args.size else print("├──",color,item,RESET,mTime)
        files.append((item,size))
    else:
        print("└──",color,item,size_color,f"[{format_size(size)}]",RESET,mTime) if args.size else print("└──",color,item,RESET,mTime)
        files.append((item,size))

if args.advice:
    print("\nI suggest you to delete or look through these files/folders:")
    counter=1
    found_file = False
    for item,size in files:
        size_color = None
        if safe_is_file(item):
            color = BLUE
        elif safe_is_dir(item):
            color = GREEN
        else:
            color = RESET
        if size >= 1073741824:
            size_color = RED
            print(str(counter)+".",color, item, size_color, f"[{format_size(size)}]", RESET)
            counter += 1
            found_file = True
        elif size >= 536870912:
            size_color = YELLOW
            print(str(counter)+".",color, item, size_color, f"[{format_size(size)}]", RESET)
            counter += 1
            found_file = True

    if not found_file:
        print(GREEN,"No files/folders found that need to be deleted.",RESET)

if args.empty:
    print("\nEmpty directories:")
    counter=1
    found_empty = False
    for item,size in files:
        if safe_is_dir(item) and is_empty_dir(item):
            print(str(counter)+".",GREEN, item, RESET)
            found_empty = True

    if not found_empty:
        print(GREEN,"No empty directories found.",RESET)