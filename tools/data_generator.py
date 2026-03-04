import sys
import argparse
import requests
import chess.pgn
import io

# --- CONFIGURATION ---
HEADERS = {"User-Agent": "ChessDataCollector/1.0 (contact@example.com)"}


def get_label(board):
    """
    Determines the label for the current board state.
    0: Nothing (Normal move)
    1: Check
    2: Checkmate
    """
    if board.is_checkmate():
        return "Checkmate"
    elif board.is_check():
        return "Check"
    return "Nothing"


def get_winner(game):
    """
    Retourne le gagnant de la partie basé sur les headers PGN.
    """
    result = game.headers.get("Result", "*")
    if result == "1-0":
        return "White"
    elif result == "0-1":
        return "Black"
    elif result == "1/2-1/2":
        return "Draw"
    return "Unknown"


def fetch_archives(username):
    url = f"https://api.chess.com/pub/player/{username}/games/archives"
    try:
        response = requests.get(url, headers=HEADERS)
        response.raise_for_status()
        return response.json().get("archives", [])
    except Exception as e:
        print(f"[!] Error fetching archives for {username}: {e}")
        return []


def process_games(archive_url, output_file):
    try:
        print(f"[*] Downloading games from: {archive_url}")
        response = requests.get(archive_url, headers=HEADERS)
        response.raise_for_status()

        games_data = response.json().get("games", [])
        print(f"    -> Found {len(games_data)} games. Processing...")

        positions_count = 0

        for game_json in games_data:
            pgn = game_json.get("pgn")
            if not pgn:
                continue

            pgn_io = io.StringIO(pgn)
            game = chess.pgn.read_game(pgn_io)

            if game is None:
                continue

            # --- MODIFICATION ICI ---
            # On récupère le gagnant une seule fois pour toute la partie
            winner = get_winner(game)

            board = game.board()

            for move in game.mainline_moves():
                board.push(move)

                fen = board.fen()
                label = get_label(board)

                # --- MODIFICATION ICI ---
                # On ajoute le winner dans la ligne de sortie
                # Format: FEN CHECK_STATUS WINNER
                if label == "Nothing":
                    output_file.write(f"{fen} {label}\n")
                else:
                    output_file.write(f"{fen} {label} {winner}\n")
                positions_count += 1

        return positions_count

    except Exception as e:
        print(f"[!] Error processing archive {archive_url}: {e}")
        return 0


def main():
    parser = argparse.ArgumentParser(
        description="Download Chess.com games and convert to FEN dataset."
    )
    parser.add_argument("username", type=str, help="The Chess.com username")
    parser.add_argument("output", type=str, help="The output text file")

    args = parser.parse_args()
    username = args.username
    output_filename = args.output

    print(f"--- STARTING DATA COLLECTION FOR: {username} ---")

    archives = fetch_archives(username)

    if not archives:
        print("[!] No archives found or user does not exist.")
        sys.exit(1)

    print(f"[*] Found {len(archives)} monthly archives.")

    total_positions = 0

    try:
        with open(output_filename, "w", encoding="utf-8") as f_out:
            # On inverse pour commencer par les parties les plus récentes si besoin,
            # sinon retirer [::-1]
            for url in archives[::-1]:
                count = process_games(url, f_out)
                total_positions += count
                print(
                    f"    -> Added {count} positions. Total so far: {total_positions}"
                )

    except KeyboardInterrupt:
        print("\n[!] Script stopped by user.")
    except Exception as e:
        print(f"\n[!] Critical Error: {e}")

    print(f"--- COMPLETED ---")
    print(f"Total positions saved to '{output_filename}': {total_positions}")


if __name__ == "__main__":
    main()
