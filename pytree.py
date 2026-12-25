from pathlib import Path
import argparse
import datetime
import os
import stat
import sys

def safe_stat(path):
    """Get file information without crashing on permission errors."""
    try:
        return path.lstat()
    except OSError:
        return None


def safe_is_file(path):
    info = safe_stat(path)
    return info is not None and stat.S_ISREG(info.st_mode)


def safe_is_dir(path):
    info = safe_stat(path)
    return info is not None and stat.S_ISDIR(info.st_mode)


def safe_is_link(path):
    info = safe_stat(path)
    return info is not None and stat.S_ISLNK(info.st_mode)


def is_empty_dir(directory):
    """Check whether a directory has no direct entries."""
    try:
        with os.scandir(directory) as entries:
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
        # Do not enter symbolic-link directories.
        dirs[:] = [
            d for d in dirs
            if not os.path.islink(os.path.join(root, d))
        ]

        for filename in filenames:
            filepath = os.path.join(root, filename)

            try:
                info = os.lstat(filepath)
                if stat.S_ISREG(info.st_mode) or stat.S_ISLNK(info.st_mode):
                    size += info.st_size
            except OSError:
                continue

    return size

parser = argparse.ArgumentParser(
    prog="pytree",
    description="A directory tree visualizer"
)

parser.add_argument(
    "path",
    nargs="?",
    default=".",
    help="The directory to inspect (default: current directory)"
)

parser.add_argument(
    "-a", "--advice",
    action="store_true",
    help="Show large files and folders worth reviewing"
)

parser.add_argument(
    "-s", "--size",
    action="store_true",
    help="Show file and folder sizes"
)

parser.add_argument(
    "--dirs-only",
    action="store_true",
    help="Show directories only"
)

parser.add_argument(
    "--files-only",
    action="store_true",
    help="Show files only"
)

parser.add_argument(
    "-e", "--empty",
    action="store_true",
    help="Show empty directories"
)

parser.add_argument(
    "-m", "--modified",
    action="store_true",
    help="Show last modified dates"
)

args = parser.parse_args()


if args.dirs_only and args.files_only:
    parser.error("--dirs-only and --files-only cannot be used together")

use_colors = sys.stdout.isatty()

if use_colors:
    RED = "\033[31m"
    YELLOW = "\033[93m"
    BLUE = "\033[34m"
    GREEN = "\033[32m"
    CYAN = "\033[36m"
    RESET = "\033[0m"
else:
    RED = YELLOW = BLUE = GREEN = CYAN = RESET = ""

def format_size(size):
    units = ["B", "KB", "MB", "GB", "TB"]

    for unit in units:
        if size < 1024:
            return f"{size:.2f} {unit}"

        size /= 1024

    return f"{size:.2f} PB"

directory = Path(args.path).expanduser()

try:
    if not directory.exists():
        parser.error(f"Path does not exist: {directory}")

    if not directory.is_dir():
        parser.error(f"Path is not a directory: {directory}")

except OSError as error:
    parser.error(f"Cannot access path: {error}")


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


# Directories first, then files, alphabetically.
items.sort(
    key=lambda item: (
        not safe_is_dir(item),
        item.name.lower()
    )
)

root_name = directory.resolve().name or str(directory.resolve())
print(f"{CYAN}{root_name}{RESET}")

# Calculate folder sizes only when needed.
calculate_sizes = args.size or args.advice

# Store information for the advice section.
records = []

for index, item in enumerate(items):

    is_last = index == len(items) - 1
    connector = "└──" if is_last else "├──"

    info = safe_stat(item)

    if info is None:
        print(
            connector,
            YELLOW,
            item.name,
            "[Unavailable / access denied]",
            RESET
        )
        continue

    # Determine item type.
    if safe_is_link(item):
        color = YELLOW
        item_type = "link"
        size = info.st_size

    elif safe_is_file(item):
        color = BLUE
        item_type = "file"
        size = info.st_size

    elif safe_is_dir(item):
        color = GREEN
        item_type = "directory"

        size = (
            get_folder_size(item)
            if calculate_sizes
            else None
        )

    else:
        color = RESET
        item_type = "other"
        size = info.st_size

    # Modified date.
    modified_date = ""

    if args.modified:
        modified_date = datetime.datetime.fromtimestamp(
            info.st_mtime
        ).strftime("%Y-%m-%d %H:%M:%S")

    # Size display.
    size_text = ""

    if args.size:
        size_text = f"[{format_size(size)}]"

    print(
        connector,
        color,
        item.name,
        RESET,
        size_text,
        modified_date
    )

    records.append((item, item_type, size))

if args.advice:

    print("\nFiles and folders worth reviewing:")

    counter = 1
    found_file = False

    for item, item_type, size in records:

        if size is None:
            continue

        if size >= 1073741824:
            size_color = RED

        elif size >= 536870912:
            size_color = YELLOW

        else:
            continue

        if item_type == "directory":
            color = GREEN
        elif item_type == "file":
            color = BLUE
        else:
            color = YELLOW

        print(
            f"{counter}.",
            color,
            item.name,
            size_color,
            f"[{format_size(size)}]",
            RESET
        )

        counter += 1
        found_file = True

    if not found_file:
        print(
            GREEN,
            "No files or folders above 512 MB found.",
            RESET
        )

if args.empty:

    print("\nEmpty directories:")

    counter = 1
    found_empty = False

    for item, item_type, size in records:

        if item_type == "directory" and is_empty_dir(item):

            print(
                f"{counter}.",
                GREEN,
                item.name,
                RESET
            )

            counter += 1
            found_empty = True

    if not found_empty:
        print(
            GREEN,
            "No empty directories found.",
            RESET
        )
