# generate_embedded.py
import pandas as pd
import zipfile
from io import BytesIO
import base64
import os

# Load the CSV (must be in same folder)
df = pd.read_csv("Crop_recommendation.csv")

# Create in-memory ZIP
buffer = BytesIO()
with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('Crop_recommendation.csv', df.to_csv(index=False))
buffer.seek(0)

# Encode to base64
b64 = base64.b64encode(buffer.read()).decode()

# Write to embedded_data.py in the SAME folder
with open("embedded_data.py", "w") as f:
    f.write(f'EMBEDDED_ZIP_B64 = """{b64}"""\n')

print("embedded_data.py created successfully!")