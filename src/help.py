import sys


def help_generator():
    """Print usage information for the generator to stderr and exit(0).

    This function writes a short usage/help message for `my_torch_generator` to
    standard error and then terminates the program with exit code 0.
    """
    print(
        "USAGE\n"
        + "\t./my_torch_generator config_file_1 nb_1 [config_file_2 nb_2...]\n"
        + "\n"
        + "DESCRIPTION\n"
        + "\tconfig_file_i\tConfiguration file containing description of a neural network we want to generate.\n"
        + "\tnb_i\tNumber of neural networks to generate based on the configuration file.\n",
        file=sys.stderr,
    )
    sys.exit(0)


def help_analyzer():
    """Print usage information for the analyzer to stderr and exit(0).

    This function writes a short usage/help message for `my_torch_analyzer` to
    standard error and then terminates the program with exit code 0.
    """
    print(
        "USAGE\n"
        + "\t./my_torch_analyzer [--predict | --train [--save SAVEFILE]] LOADFILE CHESSFILE\n"
        + "\n"
        + "DESCRIPTION\n"
        + "\t--train\tLaunch the neural network in training mode. Each chessboard in FILE must contain inputs to send to the neural network in FEN notation and the expected output separated by space. If specified, the newly trained neural network will be saved in SAVEFILE. Otherwise, it will be saved in the original LOADFILE.\n"
        + "\t--predict\tLaunch the neural network in prediction mode. Each chessboard in FILE must contain inputs to send to the neural network in FEN notation, and optionally an expected output.\n"
        + "\t--save\tSave neural network into SAVEFILE. Only works in train mode.\n"
        + "\n"
        + "\tLOADFILE\tFile containing an artificial neural network\n"
        + "\tCHESSFILE\tFile containing chessboards\n",
        file=sys.stderr,
    )
    sys.exit(0)
