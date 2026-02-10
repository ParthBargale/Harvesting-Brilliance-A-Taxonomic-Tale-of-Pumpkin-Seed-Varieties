import csv
import requests
import re
from pathlib import Path

url = 'http://127.0.0.1:5000/predict'
input_file = 'Pumpkin_Seeds_Dataset.xlsx - Pumpkin_Seeds_Dataset.csv'
output_file = 'predictions_output.csv'

csv_to_form_mapping = {
    'Area': 'area',
    'Perimeter': 'perimeter',
    'Major_Axis_Length': 'major_axis_length',
    'Minor_Axis_Length': 'minor_axis_length',
    'Convex_Area': 'convex_area',
    'Equiv_Diameter': 'equiv_diameter',
    'Eccentricity': 'eccentricity',
    'Solidity': 'solidity',
    'Extent': 'extent',
    'Roundness': 'roundness',
    'Aspect_Ration': 'aspect_ration',
    'Compactness': 'compactness'
}

csv_field_order = list(csv_to_form_mapping.keys())
form_field_order = list(csv_to_form_mapping.values())

def extract_prediction_from_html(html_text):
    match = re.search(r'<div class="prediction">(.*?)</div>', html_text, re.DOTALL)
    if match:
        return match.group(1).strip()
    return 'ERROR'

# Find starting row by counting existing rows
existing_rows = sum(1 for _ in open(output_file)) - 1  # -1 for header
start_row = existing_rows + 1

print(f"Starting from row {start_row} (already have {existing_rows} predictions)")

processed = 0
errors = 0

with open(input_file, 'r', encoding='utf-8') as infile, \
     open(output_file, 'a', newline='', encoding='utf-8') as outfile:
    
    reader = csv.DictReader(infile)
    writer = csv.writer(outfile)
    
    for row_num, row in enumerate(reader, 1):
        if row_num < start_row:
            continue
        
        try:
            form_data = {
                form_field_order[i]: row[csv_field_order[i]] 
                for i in range(len(csv_field_order))
            }
            
            response = requests.post(url, data=form_data, timeout=15)
            prediction = extract_prediction_from_html(response.text)
            
            writer.writerow([row.get('Class', ''), prediction] + [row.get(col, '') for col in csv_field_order])
            outfile.flush()
            
            processed += 1
            if processed % 50 == 0:
                print(f"Row {row_num}: Processed {processed} rows... (Errors: {errors})")
        
        except Exception as e:
            errors += 1
            print(f"Error on row {row_num}: {str(e)[:60]}")
            try:
                writer.writerow([row.get('Class', ''), f'ERROR: {str(e)[:40]}'] + [row.get(col, '') for col in csv_field_order])
                outfile.flush()
            except:
                pass

print(f"\n✓ Batch continuation complete!")
print(f"  Processed: {processed}")
print(f"  Errors: {errors}")
