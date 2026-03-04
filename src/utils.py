import json
import numpy as np


def load_config(path):
    """Load a JSON configuration file and return its contents as a Python object."""
    with open(path, "r") as f:
        return json.load(f)


def relu(x):
    """Apply the ReLU activation function"""
    return np.maximum(0, x)


def relu_derivative(x):
    """Compute the derivative of the ReLU activation function"""
    return np.where(x > 0, 1, 0)


def sigmoid(x):
    """Apply the Sigmoid activation function"""
    x = np.clip(x, -500, 500)
    return 1 / (1 + np.exp(-x))


def sigmoid_derivative(x):
    """Compute the derivative of the Sigmoid activation function"""
    sig = sigmoid(x)
    return sig * (1 - sig)


def tanh(x):
    """Apply the Tanh activation function"""
    return np.tanh(x)


def tanh_derivative(x):
    """Compute the derivative of the Tanh activation function"""
    return 1 - np.tanh(x) ** 2


def linear(x):
    """Apply the Linear activation function."""
    return x


def softmax(x):
    """Apply the Softmax activation function

    working on a vector or a batch
    """
    e_x = np.exp(
        x - np.max(x, axis=-1, keepdims=True)
    )  # np.max() is used to prevent overflow (exp(100000) for example) Oui c'est bien moi qui écris ce genre de commentaires
    return e_x / np.sum(e_x, axis=-1, keepdims=True)


ACTIVATION_MAP = {
    "relu": relu,
    "sigmoid": sigmoid,
    "tanh": tanh,
    "linear": linear,
    "softmax": softmax,
}

ACTIVATION_DERIVATIVE_MAP = {
    "relu": relu_derivative,
    "sigmoid": sigmoid_derivative,
    "tanh": tanh_derivative,
    "linear": lambda x: 1,
    "softmax": None,  # Softmax derivative is usually handled differently
}

LABELS = [
    "Nothing",
    "Check White",
    "Check Black",
    "Checkmate White",
    "Checkmate Black",
]

# 64 squares * 12 piece types + 1 turn + 4 castling rights
DEFAULT_INPUT_SIZE = 773
