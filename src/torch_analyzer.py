import pickle
import sys

import numpy as np

from src.neural_network_analyzer import NeuralNetworkBuilder
from src.utils import DEFAULT_INPUT_SIZE, LABELS

from .fen_parser import fen_to_input
from .parsing import parse_arguments_analyzer
from .help import help_analyzer


class TorchAnalyzer:
    def __init__(self):
        # Define class methods
        self.help = help_analyzer
        # Define class variables
        self.mode = ""
        self.savefile = ""
        self.loadfile = ""
        self.chessboard = ""

        self.parse_arguments = parse_arguments_analyzer

        # Analyze configuration
        self.parse_arguments(self)

    def run(self):
        try:
            config = pickle.load(open(self.loadfile, "rb"))
            nn: NeuralNetworkBuilder = NeuralNetworkBuilder(config)
            nn.build_from_file()
            if nn.input_size != DEFAULT_INPUT_SIZE:
                raise Exception(
                    "Input size mismatch between loaded model and expected size"
                )

            with open(self.chessboard, "r") as chessfile:
                correct = 0
                total = 0
                lines = chessfile.read().splitlines()
                BATCH_SIZE = config.get("hyperparameters", {}).get(
                    "batch_size", 32
                )
                EPOCHS = config.get("hyperparameters", {}).get("epochs", 20)

                batch_inputs = []
                batch_targets = []
                batch_states = []

                def process_batch(
                    inputs, targets, states, current_correct, current_total
                ):
                    inputs_array = np.array(inputs)

                    if self.mode == "predict":
                        nn.forward(inputs_array, training=False)
                        output_probs = nn.output_layer.neurons
                        predictions_idx = np.argmax(output_probs, axis=1)
                        for idx in predictions_idx:
                            print(LABELS[idx])
                        return current_correct, current_total

                    elif self.mode == "train":
                        nn.forward(inputs_array, training=True)
                        targets_array = np.array(targets)
                        output_probs = nn.output_layer.neurons
                        predictions_idx = np.argmax(output_probs, axis=1)

                        for i, pred_idx in enumerate(predictions_idx):
                            predicted_label = LABELS[pred_idx]
                            if predicted_label == states[i]:
                                current_correct += 1
                            current_total += 1

                        loss = nn.compute_loss(targets_array)
                        # print(f"Loss: {loss}")

                        default_gradient = nn.compute_gradient(targets_array)
                        nn.backward(default_gradient)
                        nn.actualize_weights()
                        return current_correct, current_total

                # Pre-process data
                all_data = []
                for line in lines:
                    try:
                        input_data = fen_to_input(line)
                    except Exception:
                        continue

                    if self.mode == "train":
                        parts = line.split(" ")
                        if parts[-1] in ["White", "Black"]:
                            state = f"{parts[-2]} {parts[-1]}"
                        else:
                            state = parts[-1]

                        if state not in LABELS:
                            continue
                        one_hot_encoded = [0] * len(LABELS)
                        one_hot_encoded[LABELS.index(state)] = 1
                        all_data.append((input_data[0], one_hot_encoded, state))
                    else:
                        all_data.append((input_data[0], None, None))

                if self.mode == "train":
                    # Balance dataset (Oversampling)
                    data_by_class = {}
                    for item in all_data:
                        state = item[2]
                        if state not in data_by_class:
                            data_by_class[state] = []
                        data_by_class[state].append(item)

                    if data_by_class:
                        max_size = max(
                            len(items) for items in data_by_class.values()
                        )
                        balanced_data = []
                        print(
                            f"Balancing dataset: Oversampling all classes to {max_size} samples..."
                        )

                        for state, items in data_by_class.items():
                            # Random oversampling
                            indices = np.random.randint(
                                0, len(items), size=max_size
                            )
                            for idx in indices:
                                balanced_data.append(items[idx])

                        all_data = balanced_data
                        print(f"New dataset size: {len(all_data)}")

                    for epoch in range(EPOCHS):
                        np.random.shuffle(all_data)
                        correct = 0
                        total = 0
                        batch_inputs = []
                        batch_targets = []
                        batch_states = []

                        for input_d, target_d, state_d in all_data:
                            batch_inputs.append(input_d)
                            batch_targets.append(target_d)
                            batch_states.append(state_d)

                            if len(batch_inputs) >= BATCH_SIZE:
                                correct, total = process_batch(
                                    batch_inputs,
                                    batch_targets,
                                    batch_states,
                                    correct,
                                    total,
                                )
                                batch_inputs = []
                                batch_targets = []
                                batch_states = []

                        if batch_inputs:
                            correct, total = process_batch(
                                batch_inputs,
                                batch_targets,
                                batch_states,
                                correct,
                                total,
                            )

                        accuracy = correct / total if total > 0 else 0
                        print(
                            f"Epoch {epoch+1}/{EPOCHS} - Accuracy: {accuracy * 100:.2f}% ({correct}/{total})"
                        )

                        # Save after each epoch
                        nn.save_network(
                            self.savefile if self.savefile else self.loadfile
                        )

                else:
                    batch_inputs = []
                    for input_d, _, _ in all_data:
                        batch_inputs.append(input_d)
                        if len(batch_inputs) >= BATCH_SIZE:
                            process_batch(batch_inputs, [], [], 0, 0)
                            batch_inputs = []
                    if batch_inputs:
                        process_batch(batch_inputs, [], [], 0, 0)

        except Exception as e:
            print(
                f"Error loading model from {self.loadfile}: {e}",
                file=sys.stderr,
            )
            sys.exit(84)
        pass
