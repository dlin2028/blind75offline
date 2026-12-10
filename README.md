# Blind 75 Offline

Practice all 75 problems in VS Code with Python 3.9 or later. Once Python and VS Code are installed, the app works offline and uses the Python standard library. You can use the built-in editor, tasks, and terminal without installing extensions.

## Practice in VS Code

1. Open the project folder in VS Code. From the Command Palette, choose **Tasks: Run Task**, then **Blind 75: Initialize**.
2. Open [the problem list](practice/README.md) after initialization. Use the Markdown preview to browse the list by topic and follow a link to a Python file.
3. Read the prompt and examples in the file. Write your solution in the starter class and save it.
4. With that file active, run **Blind 75: Run Examples**. Check the results in the integrated terminal. You can also use the Command Palette command **Tasks: Run Test Task**.
5. Run **Blind 75: Submit** to grade the saved solution against all bundled cases. A passing submission records the problem as solved.
6. Run **Blind 75: Show Progress** to see which problems you have solved.

Initialize again to recreate missing files. It preserves existing solutions. To back up your work, copy both `practice/` and `.leetoffline/`.

VS Code requires workspace trust to run tasks. If it opens this folder in Restricted Mode, you can use the terminal commands below or trust this folder through VS Code.

## Practice from a terminal

Run these commands from the project folder. Replace `1` with the problem ID or the path to its generated Python file.

```sh
python3 leetoffline.py init
python3 leetoffline.py run 1
python3 leetoffline.py submit 1
python3 leetoffline.py progress
```

Submit checks the examples, deterministic edge cases, and stress cases built
from each problem's constraints. The judge reports the first failing case.
Each run has a five-second wall-clock budget and a 256 MiB Python worker
memory budget on macOS, Linux, and Windows. Time includes interpreter startup,
input preparation, and result checking. Limits reflect the local machine.
Use Python 3.11 or later for recursive solutions on deep inputs.

Run code you trust. Submissions run with your local user permissions.

Run the judge regression tests with `python3 -m unittest discover -s tests`.

Problem selection follows Yangshun Tay’s Blind 75 list. [Roster by topic](https://devsunite.com/resources/dsa-sheets/blind-75).
