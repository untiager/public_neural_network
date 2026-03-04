import sys
from .parsing import parse_arguments_generator
from .help import help_generator
from .neural_network import generate_network_from_config


class TorchGenerator:
    def __init__(self):
        # Define class methods
        self.help = help_generator
        self.parse_arguments = parse_arguments_generator

        # Define class variables
        self.config_files = []

        # Analyser configuration
        self.parse_arguments(self)

    def run(self):
        print("Running Torch Generator")
        print(f"Generating {len(self.config_files)} network(s)...\n")

        for config_info in self.config_files:
            config_filename: str = config_info["filename"]
            num_networks: int = int(config_info["nb"])
            config_json: dict = config_info["config"]

            print(f"Processing: {config_filename}")
            print(f"Number of networks to generate: {num_networks}\n")
            # Extract base name for output files
            base_name = config_filename.rsplit('.', 1)[0]
            network_name = config_json.get("network_name", "network")

            for i in range(num_networks):
                if num_networks > 1:
                    output_filename = f"{base_name}_{i+1}.nn"
                else:
                    output_filename = f"{base_name}.nn"

                print(f"\n--- Generating network {i+1}/{num_networks} ---")
                try:
                    generate_network_from_config(output_filename, config_json)
                    print(f"Successfully generated: {output_filename}\n")
                except Exception as e:
                    print(f"Error generating {output_filename}: {e}\n")
