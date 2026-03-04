import numpy as np


def fen_to_input(fen_string, maximal_data: bool = False) -> np.ndarray:
    """Convert a FEN string into a numeric numpy input vector suitable for the network.

    The function parses a FEN string and returns a 2D numpy array with shape (1, N)
    where N is 773 (without maximal_data) or 783 (with maximal_data=True).

    Format expected
    ---------------
    A standard FEN with 6 space-separated fields:
    1) board layout (8 rows separated by '/')
    2) active color ('w' or 'b')
    3) castling availability (e.g. 'KQkq' or '-')
    4) en passant target square (e.g. 'e3' or '-')
    5) halfmove clock (integer)
    6) fullmove number (integer)

    Parameters
    ----------
    fen_string : str
        The FEN string to parse.
    maximal_data : bool, optional
        If True, the returned vector includes en-passant one-hot(8) and the
        halfmove/fullmove integers (total length 783). Default is False.

    Returns
    -------
    numpy.ndarray
        A 2D array of shape (1, 773) or (1, 783).

    Raises
    ------
    ValueError
        If the FEN string is malformed (wrong number of fields, bad characters,
        invalid castling flags, invalid en-passant, or non-numeric move counters).
    """
    # Mapping pieces to indices for One-Hot Encoding
    # 0-5: Black pieces (p, r, n, b, q, k)
    # 6-11: White pieces (P, R, N, B, Q, K)
    piece_to_index = {
        "p": 0,
        "r": 1,
        "n": 2,
        "b": 3,
        "q": 4,
        "k": 5,
        "P": 6,
        "R": 7,
        "N": 8,
        "B": 9,
        "Q": 10,
        "K": 11,
    }

    input_result = []

    parts = fen_string.split(" ")
    if len(parts) < 6:
        raise ValueError("FEN string must have 6 parts")

    board_part = parts[0]
    rows = board_part.split("/")
    if len(rows) != 8:
        raise ValueError("FEN string must have 8 rows")

    # Process board (One-Hot Encoding)
    for row in rows:
        for char in row:
            if char.isdigit():
                # Empty squares: 12 zeros per square
                for _ in range(int(char)):
                    input_result.extend([0] * 12)
            elif char in piece_to_index:
                # Piece square: 1 one and 11 zeros
                one_hot = [0] * 12
                one_hot[piece_to_index[char]] = 1
                input_result.extend(one_hot)
            else:
                raise ValueError(f"Invalid character in FEN string: {char}")

    turn_part = parts[1]  # 'w' or 'b'
    if turn_part == "w":
        turn = 0
    elif turn_part == "b":
        turn = 1
    else:
        raise ValueError("Invalid turn in FEN string")
    input_result.append(turn)

    castling_rights = parts[2]
    if len(castling_rights) > 4:
        raise ValueError("Invalid castling rights in FEN string")
    k_white = 0
    q_white = 0
    k_black = 0
    q_black = 0
    if castling_rights != "-":
        for char in castling_rights:
            if char not in "KQkq":
                raise ValueError(
                    f"Invalid castling rights in FEN string: {char}"
                )
            elif char == "K":
                k_white = 1
            elif char == "Q":
                q_white = 1
            elif char == "k":
                k_black = 1
            elif char == "q":
                q_black = 1
    input_result.extend([k_white, q_white, k_black, q_black])

    if maximal_data:
        ep_part = parts[3]
        ep_vector = [0] * 8
        if ep_part != "-":
            if len(ep_part) != 2:
                raise ValueError("Invalid en passant square in FEN string")
            char = ep_part[0]
            char_list = "abcdefgh"
            if char in char_list:
                index = char_list.index(char)
                ep_vector[index] = 1
        input_result.extend(ep_vector)

        if not parts[4].isdigit():
            raise ValueError("Invalid half move clock in FEN string")
        input_result.append(int(parts[4]))

        if not parts[5].isdigit():
            raise ValueError("Invalid full move number in FEN string")
        input_result.append(int(parts[5]))

    return np.array(input_result).reshape(
        1, -1
    )  # size: (1, 69) or size: (1, 79) if maximal data
