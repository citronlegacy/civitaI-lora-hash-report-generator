import gradio as gr
import os
import csv
import hashlib
import requests
import time
from pathlib import Path
from safetensors import safe_open
from datetime import datetime
from tqdm import tqdm

# Create reports folder
reports_dir = Path(__file__).parent / 'reports'
reports_dir.mkdir(exist_ok=True)

def get_sha(file_path):
    try:
        with safe_open(file_path, framework="pt") as f:
            metadata = f.metadata
            if "sshs_model_hash" in metadata:
                return metadata["sshs_model_hash"]
    except:
        pass
    hash_sha256 = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_sha256.update(chunk)
    return hash_sha256.hexdigest()

def generate_sha_report(folder_path):
    if not os.path.isdir(folder_path):
        return "Invalid directory."
    
    results = []
    id_counter = 1
    all_files = []
    for root, dirs, files in os.walk(folder_path):
        for file in files:
            if file.endswith('.safetensors'):
                filepath = os.path.join(root, file)
                all_files.append((filepath, file))
    
    for filepath, file in tqdm(all_files, desc="Processing .safetensors files"):
        sha = get_sha(filepath)
        results.append({
            'id': id_counter,
            'filename': file,
            'sha': sha,
            'filepath': os.path.abspath(filepath)
        })
        id_counter += 1
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    csv_path = reports_dir / f'lora_sha_report_{timestamp}.csv'
    with open(csv_path, 'w', newline='') as csvfile:
        fieldnames = ['id', 'filename', 'sha', 'filepath']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        for row in results:
            writer.writerow(row)
    return f"SHA report generated: {csv_path}"

def get_civitai_link(sha):
    url = f"https://civitai.com/api/v1/model-versions/by-hash/{sha}"
    try:
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            if data:
                model_id = data.get('modelId')
                if model_id:
                    return f"https://civitai.com/models/{model_id}"
    except:
        pass
    return "none"

def generate_civitai_report(csv_path):
    if not Path(csv_path).exists():
        return "CSV file not found."
    
    results = []
    with open(csv_path, 'r') as csvfile:
        reader = csv.DictReader(csvfile)
        rows = list(reader)
    
    print(f"Processing {len(rows)} rows")
    for row in tqdm(rows, desc="Querying CivitAI API"):
        if 'id' not in row or 'sha' not in row:
            continue
        id_ = row['id']
        sha = row['sha']
        link = get_civitai_link(sha)
        time.sleep(0.1)  # Rate limit: 10 calls per second
        results.append({
            'id': id_,
            'sha': sha,
            'civitAI_link': link
        })
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = reports_dir / f'civitai_lora_report_{timestamp}.csv'
    with open(output_path, 'w', newline='') as csvfile:
        fieldnames = ['id', 'sha', 'civitAI_link']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        for row in results:
            writer.writerow(row)
    return f"CivitAI report generated: {output_path}"

def combine_reports(csv1_path, csv2_path):
    if not Path(csv1_path).exists():
        return f"App1 CSV not found: {csv1_path}"
    if not Path(csv2_path).exists():
        return f"App2 CSV not found: {csv2_path}"
    
    app1_data = {}
    with open(csv1_path, 'r') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            if 'id' in row:
                app1_data[row['id']] = {
                    'filename': row.get('filename', ''),
                    'sha': row.get('sha', ''),
                    'filepath': row.get('filepath', '')
                }
    
    app2_data = {}
    with open(csv2_path, 'r') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            if 'id' in row:
                app2_data[row['id']] = row.get('civitAI_link', 'none')
    
    results = []
    for id_, data in app1_data.items():
        link = app2_data.get(id_, 'none')
        results.append({
            'id': id_,
            'filename': data['filename'],
            'sha': data['sha'],
            'filepath': data['filepath'],
            'civitAI_link': link
        })
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = reports_dir / f'combined_report_{timestamp}.csv'
    with open(output_path, 'w', newline='') as csvfile:
        fieldnames = ['id', 'filename', 'sha', 'filepath', 'civitAI_link']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        for row in results:
            writer.writerow(row)
def generate_all_reports(folder_path):
    # Step 1: Generate SHA report
    sha_result = generate_sha_report(folder_path)
    if "Invalid directory" in sha_result:
        return sha_result
    
    # Extract the SHA report path
    sha_path = sha_result.split(": ")[1].strip()
    
    # Step 2: Generate CivitAI report
    civitai_result = generate_civitai_report(sha_path)
    if "CSV file not found" in civitai_result:
        return civitai_result
    
    # Extract the CivitAI report path
    civitai_path = civitai_result.split(": ")[1].strip()
    
    # Step 3: Combine reports
    combined_result = combine_reports(sha_path, civitai_path)
    
    return f"All reports generated:\n{sha_result}\n{civitai_result}\n{combined_result}"
with gr.Blocks() as demo:
    gr.Markdown("# CivitAI LoRA Hash Report Generator")
    gr.Markdown("""
    This app helps generate reports for LoRA models by calculating hashes and querying CivitAI for links.
    
    - **Generate SHA Report**: Enter a folder path to scan for `.safetensors` files and create a CSV with IDs, filenames, SHAs, and filepaths.
    - **Generate CivitAI Report**: Provide a SHA report CSV to query CivitAI API and generate links to model pages.
    - **Combine Reports**: Merge SHA and CivitAI reports into one combined CSV.
    - **Generate All Reports**: Run all steps with just a folder path.
    
    Repository: [https://github.com/citronlegacy/civitaI-lora-hash-report-generator](https://github.com/citronlegacy/civitaI-lora-hash-report-generator)
    """)
        
    folder_input = gr.Textbox(label="Path to folder for SHA report", placeholder="/path/to/loras")
    sha_report_input = gr.Textbox(label="Path to LoRA SHA report CSV", placeholder="/path/to/lora_sha_report.csv")
    civitai_report_input = gr.Textbox(label="Path to CivitAI report CSV", placeholder="/path/to/civitai_lora_report.csv")
    
    with gr.Row():
        btn1 = gr.Button("Generate SHA Report")
        btn2 = gr.Button("Generate CivitAI Report")
        btn3 = gr.Button("Combine Reports")
        btn4 = gr.Button("Generate All Reports")
    
    output = gr.Textbox(label="Output", lines=10)
    
    btn1.click(generate_sha_report, inputs=folder_input, outputs=output)
    btn2.click(generate_civitai_report, inputs=sha_report_input, outputs=output)
    btn3.click(combine_reports, inputs=[sha_report_input, civitai_report_input], outputs=output)
    btn4.click(generate_all_reports, inputs=folder_input, outputs=output)

if __name__ == "__main__":
    demo.launch()