from pathlib import Path

directory = Path(".")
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

items = sorted(
    directory.iterdir(),
    key=lambda item: (item.is_file(), item.name.lower())
)

print(directory.resolve().name)

files = []

for index, item in enumerate(items):
    is_last = index == len(items) - 1
    color = None
    size_color=None
    size = item.stat().st_size
    if size >= 1073741824:
        size_color = RED
    elif size >= 536870912:
        size_color = YELLOW
    elif size <= 536870912:
        size_color = GREEN
    if not is_last:
        if item.is_file():
            color = BLUE
        elif item.is_dir():
            color = GREEN
        else:
            color = RESET
        print("├──",color,item,size_color,size_color,f"[{format_size(size)}]",RESET)
        files.append((item,size))
    else:
        print("├──",color,item,size_color,size_color,f"[{format_size(size)}]",RESET)
        files.append((item,size))

print("\n","I suggest you to delete these files:")
counter=1
for item,size in files:
    size_color = None
    if size >= 1073741824:
        size_color = RED
        print(counter, item, size_color, f"[{format_size(size)}]", RESET)
    elif size >= 536870912:
        size_color = YELLOW
        print(counter, item, size_color, f"[{format_size(size)}]", RESET)
    counter+=1
