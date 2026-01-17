# CivitAI LoRA Hash Report Generator

A Gradio web app for generating LoRA hash reports and querying CivitAI for model links.

## Features

- **Generate SHA Report**: Scans a folder for `.safetensors` files, calculates SHA-256 hashes (or uses metadata if available), and generates a CSV report.
- **Generate CivitAI Report**: Takes a SHA report CSV and queries the CivitAI API to find model links for each hash.
- **Combine Reports**: Merges the SHA report and CivitAI report into a single combined CSV.
- **Generate All Reports**: Runs all three steps automatically with just a folder path.

## Installation

1. Clone or download the repository.
2. Navigate to the `CivitAI-Lora-Hash-Report-Generator` folder.
3. Run `./install_requirements.sh` to set up the virtual environment and install dependencies.
4. Run `./run_app.sh` to launch the Gradio web interface.

## Usage

- Enter the required paths in the input fields.
- Click the buttons to perform the desired actions.
- Outputs will display the paths to the generated CSV files.

## How It Works

1. **SHA Report**: Processes `.safetensors` files recursively, extracting or computing hashes.
2. **CivitAI Report**: Queries CivitAI's API with hashes to retrieve model page links (rate-limited to 10 requests/second).
3. **Combined Report**: Joins data by ID for a complete report.

## Repository

Find the source code at: [https://github.com/citronlegacy/civitaI-lora-hash-report-generator](https://github.com/citronlegacy/civitaI-lora-hash-report-generator)