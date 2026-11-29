# PyTree
This python script is a special script that builds one layer tree of files/folders in a windows terminal(powershell or CMD) using the provided .bat file to use the arguments.

# Command and arguments
The command is "pytree ..." **(execute it inside the folder. And it uses the pytree.bat file to use the "pytree" command. Otherwise, execute 'python "pytree.py" [args]')**
```
usage: pytree [-h] [-a] [-s] [--dirs-only] [--files-only] [-e] [-m] [path]

A directory tree visualizer

positional arguments:
  path            The path of the directory

options:
  -h, --help      show this help message and exit
  -a, --advice    Show recommended files for deletion
  -s, --size      Show the sizes of the files
  --dirs-only     Only show directories
  --files-only    Only show files
  -e, --empty     Show empty directories
  -m, --modified  Show the last modified date
```
This is an example output with arguments --advice, --size:
<img width="737" height="330" alt="image" src="https://github.com/user-attachments/assets/73b6ffe5-b3f0-45e0-a729-d22e3669a5e9" />
