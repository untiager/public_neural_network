import pickle
import numpy as np
from typing import List, Dict, Any

from src.utils import DEFAULT_INPUT_SIZE


class NeuralNetwork:
    def __init__(self):
        self.layers = []
        self.network_name = ""
        self.hyperparameters = {}

    def add_layer(self, layer_config: Dict[str, Any]):
        """Add a layer to the network"""
        self.layers.append(layer_config)

    def initialize_weights(
        self, input_size: int, output_size: int, init_method: str = "he_normal"
    ) -> tuple:
        """
        Initialize weights and biases based on the initialization method

        Args:
            input_size: Number of input neurons
            output_size: Number of output neurons
            init_method: Initialization method (he_normal, xavier, random)

        Returns:
            tuple: (weights, biases)
        """
        if init_method == "he_normal":
            # He initialization
            std = np.sqrt(2.0 / input_size)
            weights = np.random.randn(input_size, output_size) * std
        elif init_method == "xavier":
            # Xavier initialization
            std = np.sqrt(2.0 / (input_size + output_size))
            weights = np.random.randn(input_size, output_size) * std
        else:
            # Random initialization
            weights = np.random.randn(input_size, output_size) * 0.01

        # Biases initialized to zeros
        biases = np.zeros((1, output_size))

        return weights, biases

    def build_from_config(self, config: Dict[str, Any]):
        """
        Build the neural network from a configuration dictionary

        Args:
            config: Configuration dictionary loaded from .conf file
        """
        self.network_name = config.get("network_name", "unnamed_network")
        self.hyperparameters = config.get("hyperparameters", {})

        layers_config: List[Dict] = config.get("layers", [])

        # Process layers and initialize weights
        network_data = {
            "network_name": self.network_name,
            "hyperparameters": self.hyperparameters,
            "layers_config": [],
            "weights": [],
            "biases": [],
        }

        default_layer_size = 10
        prev_size = None

        for i, layer_config in enumerate(layers_config):
            layer_type = layer_config.get("type")
            layer_size = layer_config.get("size", None)

            if layer_type == "input":
                layer_size = DEFAULT_INPUT_SIZE
                # Input layer - just store the size
                network_data["layers_config"].append(
                    {
                        "type": "input",
                        "size": DEFAULT_INPUT_SIZE,
                        "comment": layer_config.get("comment", ""),
                    }
                )

            elif layer_type == "dense" or layer_type == "output":
                layer_size = layer_size if layer_size else default_layer_size
                # Dense/Output layer - initialize weights
                activation = layer_config.get("activation", "linear")
                weight_init = layer_config.get("weight_init", "he_normal")
                dropout = layer_config.get("dropout", 0.0)

                if prev_size is None:
                    raise ValueError(
                        f"Previous layer size is undefined before layer {i}."
                    )
                # Initialize weights and biases

                weights, biases = self.initialize_weights(
                    prev_size, layer_size, weight_init
                )

                network_data["weights"].append(weights)
                network_data["biases"].append(biases)

                network_data["layers_config"].append(
                    {
                        "type": layer_type,
                        "size": layer_size,
                        "activation": activation,
                        "weight_init": weight_init,
                        "dropout": dropout,
                        "input_size": prev_size,
                        "output_size": layer_size,
                        "weights": weights,
                        "biases": biases,
                        "comment": layer_config.get("comment", ""),
                    }
                )
            prev_size = layer_size

        return network_data

    def save(self, filename: str, network_data: Dict[str, Any]):
        """
        Save the complete network state to a .nn file

        Args:
            filename: Output filename (should end with .nn)
            network_data: Dictionary containing network configuration and weights
        """
        if not filename.endswith(".nn"):
            filename += ".nn"

        # Write in binary mode
        with open(filename, "wb") as file:
            pickle.dump(network_data, file)

        print(f"Network saved to {filename}")
        print(f"Network name: {network_data.get('network_name', 'N/A')}")
        print(f"Total layers: {len(network_data['layers_config'])}")
        print(f"Weight matrices: {len(network_data['weights'])}")

    @staticmethod
    def load(filename: str) -> Dict[str, Any]:
        """
        Static method to load a network from a .nn file

        Args:
            filename: Input filename (.nn file)

        Returns:
            Dictionary containing the complete network data
        """
        with open(filename, "rb") as file:
            network_data = pickle.load(file)

        print(f"Network loaded from {filename}")
        print(f"Network name: {network_data.get('network_name', 'N/A')}")
        print(f"Total layers: {len(network_data['layers_config'])}")
        print(f"Weight matrices: {len(network_data['weights'])}")

        return network_data

    @staticmethod
    def print_network_info(network_data: Dict[str, Any]):
        """
        Print detailed information about the network

        Args:
            network_data: Network data dictionary
        """
        print("\n" + "=" * 60)
        print(f"Network: {network_data.get('network_name', 'N/A')}")
        print("=" * 60)

        # Hyperparameters
        if network_data.get("hyperparameters"):
            print("\nHyperparameters:")
            for key, value in network_data["hyperparameters"].items():
                print(f"  {key}: {value}")

        # Layers
        print("\nLayers:")
        weight_idx = 0
        for i, layer in enumerate(network_data["layers_config"]):
            layer_type = layer.get("type")
            layer_size = layer.get("size")

            print(f"\n  Layer {i+1}: {layer_type.upper()}")
            print(f"    Size: {layer_size}")

            if layer.get("activation"):
                print(f"    Activation: {layer['activation']}")

            # if layer_type in ['dense', 'output']:
            # weights: np.ndarray = network_data['weights'][weight_idx]
            # biases: np.ndarray = network_data['biases'][weight_idx]
            # print(f"    Weights shape: {weights.shape}")
            # print(f"    Biases shape: {biases.shape}")
            # print(f"    Total parameters: {weights.size + biases.size}")
            # weight_idx += 1

            if layer.get("comment"):
                print(f"    Comment: {layer['comment']}")

        # Total parameters
        total_params = sum(
            w.size + b.size
            for w, b in zip(network_data["weights"], network_data["biases"])
        )
        print(f"\nTotal parameters: {total_params:,}")
        print("=" * 60 + "\n")


def generate_network_from_config(output_path: str, config_json: Dict):
    """
    Generate a .nn file from a configuration file

    Args:
        output_path: Path for the output .nn file
        config_json: Dictionary containing the network configuration
    """

    network = NeuralNetwork()
    network_data = network.build_from_config(config_json)

    network.save(output_path, network_data)
    NeuralNetwork.print_network_info(network_data)

    return network_data
