import sys
from src.utils import load_config


def parse_arguments_generator(self):
    index = 0

    if len(sys.argv) < 2 or sys.argv[1] in ["-h", "--help"]:
        self.help()
        return

    args = sys.argv[1:]
    try:
        while index < len(args):
            config_file = args[index]
            if index + 1 >= len(args):
                raise Exception(
                    "Config file or number of neural networks to generate is missing"
                )
            config = load_config(config_file)
            self.config_files.append(
                {
                    "filename": config_file,
                    "nb": int(args[index + 1]),
                    "config": config,
                }
            )
            index += 2
    except Exception as e:
        raise Exception(f"Error parsing arguments: {str(e)}")

    if len(self.config_files) == 0:
        raise Exception("Config file is missing")


def parse_arguments_analyzer(self):
    """Parse command-line arguments for the analyzer program and populate `self`.

    Expected behavior
    -----------------
    - Reads arguments from `sys.argv[1:]`.
    - Recognizes `--train` or `--predict` to set `self.mode` to 'train' or 'predict'.
    - Optionally recognizes `--save SAVEFILE` to set `self.savefile` (only valid in train mode).
    - The first non-option argument is treated as `self.loadfile`, the second as `self.chessfile`.
    - On `-h` or `--help`, calls `self.help()` which is expected to terminate the program.

    Side effects (mutates attributes on `self`)
    -------------------------------------------
    - `self.mode`: set to 'train' or 'predict'
    - `self.savefile`: set when `--save` is provided
    - `self.loadfile`, `self.chessfile`: set to provided filenames

    Raises
    ------
    Exception
        For multiple modes, missing mode, missing files, or incompatible `--save` usage.
    """
    args = sys.argv[1:]
    index = 0

    while index < len(args):
        arg = args[index]
        # print(f"Parsing argument: {arg}")

        if arg in ["-h", "--help"]:
            self.help()

        elif arg in ["--train", "--predict"]:
            if self.mode != "":
                raise Exception("Multiple modes provided")
            self.mode = arg[2:]
            index += 1

        elif arg == "--save":
            if index + 1 >= len(args) or args[index + 1] == "":
                raise Exception("Save file name is missing")
            self.savefile = args[index + 1]
            index += 2

        else:
            if self.loadfile == "":
                self.loadfile = arg
            elif self.chessboard == "":
                self.chessboard = arg
            else:
                raise Exception("Multiple files provided")
            index += 1

    if self.mode == "":
        raise Exception("MODE must be either --train or --predict")
    if self.loadfile == "" and self.chessboard == "":
        raise Exception("File to analyze is missing")
    if self.savefile != "" and not self.mode == "train":
        raise Exception("--save option is only compatible with --train mode")
