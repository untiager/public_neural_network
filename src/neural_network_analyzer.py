import pickle
import numpy as np

from src.utils import ACTIVATION_DERIVATIVE_MAP, ACTIVATION_MAP


class NeuralNetworkBuilder:
    def __init__(self, config):
        self.config = config
        self.network_name = None
        self.input_size = None
        self.layers: list[Layer] = []
        self.output_layer: Layer = None
        self.iterations = 0

        required_keys = {
            "network_name",
            "hyperparameters",
            "layers_config",
            "weights",
            "biases",
        }
        if not required_keys.issubset(self.config.keys()):
            raise Exception(
                f"Invalid configuration for Neural Network (missing keys), the model has: {self.config.keys()}"
            )

    def build_from_file(self):
        # print(f"Building Neural Network: {self.config['network_name']}")
        self.network_name = self.config["network_name"]

        for i, layer in enumerate(self.config["layers_config"]):
            type = layer.get("type", "dense")
            if type == "input":
                self.input_size = layer.get("size", None)
                continue
            weights = layer.get("weights", None)
            biases = layer.get("biases", None)
            activation = layer.get("activation", None)
            input_size = layer.get("input_size", None)
            output_size = layer.get("output_size", None)
            dropout = layer.get("dropout", 0.0)

            if (
                biases is None
                or weights is None
                or activation is None
                or input_size is None
                or output_size is None
            ):
                raise Exception(
                    f"Invalid layer configuration at index {i}: {layer}"
                )

            new_layer = Layer(
                layer,
                weights,
                biases,
                activation,
                type,
                input_size,
                output_size,
                dropout,
            )
            self.layers.append(new_layer)
            if type == "output":
                self.output_layer = new_layer

    def save_network(self, filename):
        layer_idx = 0
        for config_layer in self.config["layers_config"]:
            if config_layer.get("type") == "input":
                continue

            if layer_idx < len(self.layers):
                obj_layer = self.layers[layer_idx]
                config_layer["weights"] = obj_layer.weights
                config_layer["biases"] = obj_layer.biases
                layer_idx += 1

        with open(filename, "wb") as f:
            pickle.dump(self.config, f)
        print(f"Network saved to {filename}")

    def forward(self, inputs, training=False):
        current_inputs = inputs
        for i, layer in enumerate(self.layers):
            current_inputs = layer.forward(current_inputs, training=training)

    def compute_loss(self, target):
        if self.output_layer is None:
            raise Exception("No output layer found in the network")
        predicted = self.output_layer.neurons

        target_array = np.array(target)
        if len(target_array.shape) == 1:
            target_array = target_array.reshape(1, -1)

        predicted_clipped = np.clip(predicted, 1e-15, 1 - 1e-15)
        correct_confidences = np.sum(predicted_clipped * target_array, axis=1)
        negative_log_likelihoods = -np.log(correct_confidences)

        return np.mean(negative_log_likelihoods)

    def compute_gradient(self, target: list):
        return self.output_layer.neurons - np.array(target)  # gradient

    def backward(self, default_gradient):
        dinputs = default_gradient
        for layer in reversed(self.layers):
            dinputs = layer.backward(dinputs)

    def actualize_weights(self):
        lr = self.config["hyperparameters"].get("learning_rate", 0.01)
        optimizer = self.config["hyperparameters"].get("optimizer", "adam")
        self.iterations += 1

        batch_size = 1
        if self.layers and self.layers[0].inputs is not None:
            batch_size = self.layers[0].inputs.shape[0]

        beta_1 = 0.9
        beta_2 = 0.999
        epsilon = 1e-7

        for layer in self.layers:
            if layer.dweights is not None and layer.dbiases is not None:
                dweights = layer.dweights / batch_size
                dbiases = layer.dbiases / batch_size

                if optimizer == "adam":
                    layer.m_weights = beta_1 * layer.m_weights + (1 - beta_1) * dweights
                    layer.m_biases = beta_1 * layer.m_biases + (1 - beta_1) * dbiases

                    layer.v_weights = beta_2 * layer.v_weights + (1 - beta_2) * (dweights ** 2)
                    layer.v_biases = beta_2 * layer.v_biases + (1 - beta_2) * (dbiases ** 2)

                    m_weights_corr = layer.m_weights / (1 - beta_1 ** self.iterations)
                    m_biases_corr = layer.m_biases / (1 - beta_1 ** self.iterations)
                    v_weights_corr = layer.v_weights / (1 - beta_2 ** self.iterations)
                    v_biases_corr = layer.v_biases / (1 - beta_2 ** self.iterations)

                    layer.weights -= lr * m_weights_corr / (np.sqrt(v_weights_corr) + epsilon)
                    layer.biases -= lr * m_biases_corr / (np.sqrt(v_biases_corr) + epsilon)
                else:
                    layer.weights -= lr * dweights
                    layer.biases -= lr * dbiases


class Layer:
    def __init__(
        self,
        layer_config,
        weights,
        biases,
        activation,
        type,
        input_size,
        output_size,
        dropout=0.0,
    ):
        self.layer_config = layer_config

        self.weights: np.ndarray = np.array(weights)  # c'est les inputs weights
        self.biases: np.ndarray = np.array(
            biases
        )  # c'est les biais de chaque neuronne du layer
        self.type = type
        # self.input_size = input_size
        # self.output_size = output_size
        self.inputs: np.ndarray = None
        self.before_activation: np.ndarray = None
        self.neurons: np.ndarray = None
        self.dropout_rate = dropout
        self.binary_mask = None

        if activation not in ["relu", "sigmoid", "tanh", "linear", "softmax"]:
            raise ValueError(f"Unsupported activation function: {activation}")
        self.activation_fct = ACTIVATION_MAP[activation]
        self.activation_derivative_fct = ACTIVATION_DERIVATIVE_MAP[activation]

        self.dweights: np.ndarray = None
        self.dbiases: np.ndarray = None

        # Adam cache
        self.m_weights = np.zeros_like(self.weights)
        self.v_weights = np.zeros_like(self.weights)
        self.m_biases = np.zeros_like(self.biases)
        self.v_biases = np.zeros_like(self.biases)

    def forward(self, inputs, training=False):
        self.inputs = inputs
        self.before_activation = np.dot(inputs, self.weights) + self.biases
        self.neurons = self.activation_fct(self.before_activation)

        if training and self.dropout_rate > 0:
            self.binary_mask = np.random.binomial(
                1, 1 - self.dropout_rate, size=self.neurons.shape
            ) / (1 - self.dropout_rate)
            self.neurons *= self.binary_mask

        return self.neurons
        # if self.type == "output":
        #     print(*self.neurons, sep="\n")

    def backward(self, dvalues):
        if self.activation_derivative_fct is not None:
            dvalues = dvalues * self.activation_derivative_fct(
                self.before_activation
            )

        if self.dropout_rate > 0 and self.binary_mask is not None:
            dvalues *= self.binary_mask

        self.dweights = np.dot(self.inputs.T, dvalues)
        self.dbiases = np.sum(dvalues, axis=0, keepdims=True)
        dinputs = np.dot(dvalues, self.weights.T)
        return dinputs
