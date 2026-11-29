from pathlib import Path
import argparse, datetime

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
RED = "\033[31m"
YELLOW = "\033[93m"
BLUE = "\033[34m"
GREEN = "\033[32m"
RESET = "\033[0m"

def format_size(size):
    units = ["B", "KB", "MB", "GB", "TB"]
    for unit in units:
        if size < 1024:
            return f"{size:.2f} {unit}"
        size /= 1024
    return f"{size:.2f} PB"

if args.dirs_only:
    items = [item for item in directory.iterdir() if item.is_dir()]
elif args.files_only:
    items = [item for item in directory.iterdir() if item.is_file()]
else:
    items = sorted(
        directory.iterdir(),
        key=lambda item: (item.is_file(), item.name.lower())
    )

def get_folder_size(dir):
    size = 0
    for item in dir.rglob("*"):
        if item.is_file():
            size += item.stat().st_size
    return size

print(directory.resolve().name)

files = []

for index, item in enumerate(items):
    is_last = index == len(items) - 1
    color = None
    size_color=None
    size = item.stat().st_size
    mTime = datetime.datetime.fromtimestamp(item.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S")
    if not args.modified:
        mTime=""
    if item.is_file():
        color = BLUE
    elif item.is_dir():
        color = GREEN
        size = get_folder_size(item)
    else:
        color = RESET
    if size >= 1073741824:
        size_color = RED
    elif size >= 536870912:
        size_color = YELLOW
    elif size <= 536870912:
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
        if item.is_file():
            color = BLUE
        elif item.is_dir():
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
        if item.is_dir() and size==0:
            print(str(counter)+".",GREEN, item, RESET)
            found_empty = True

    if not found_empty:
        print(GREEN,"No empty directories found.",RESET)