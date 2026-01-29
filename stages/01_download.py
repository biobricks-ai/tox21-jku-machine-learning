import requests
import os
import zipfile

url = "https://bioinf.jku.at/research/DeepTox/tox21.zip"
download_dir = "download"
os.makedirs(download_dir, exist_ok=True)
zip_path = os.path.join(download_dir, "tox21.zip")

print(f"Downloading {url}...")
response = requests.get(url, stream=True)
response.raise_for_status()

with open(zip_path, 'wb') as f:
    for chunk in response.iter_content(chunk_size=8192):
        f.write(chunk)

print("Download complete. Extracting...")
with zipfile.ZipFile(zip_path, 'r') as zip_ref:
    zip_ref.extractall(download_dir)

print("Extraction complete.")
