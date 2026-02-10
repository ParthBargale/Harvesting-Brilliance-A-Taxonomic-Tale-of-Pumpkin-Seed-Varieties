import csv
import requests
import sys
from pathlib import Path
import re

# Configuration
url = 'http://127.0.0.1:5000/predict'
input_file = 'Pumpkin_Seeds_Dataset.xlsx - Pumpkin_Seeds_Dataset.csv'
output_file = 'predictions_output.csv'

# Map CSV column names to form field names (Flask expects lowercase with underscores)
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
    """Extract prediction text from HTML response."""
    match = re.search(r'<div class="prediction">(.*?)</div>', html_text, re.DOTALL)
    if match:
        return match.group(1).strip()
    return 'ERROR'

def main():
    processed = 0
    errors = 0
    
    try:
        with open(input_file, 'r', encoding='utf-8') as infile, \
             open(output_file, 'a', newline='', encoding='utf-8') as outfile:
            
            reader = csv.DictReader(infile)
            writer = csv.writer(outfile)
            
            # Check if file is empty (need to write header)
            outfile.seek(0, 2)  # Seek to end
            file_size = outfile.tell()
            
            if file_size == 0:
                # New file, write header
                writer.writerow(['Original_Class', 'Predicted_Class'] + csv_field_order)
                start_row = 1
            else:
                # Appending, skip to next row
                start_row = sum(1 for line in open(output_file)) 
            
            for row_num, row in enumerate(reader, 1):
                if row_num < start_row:
                    continue
                    
                try:
                    import time
                    time.sleep(0.1)  # Small delay to reduce server load
                    
                    # Extract features and map CSV columns to Flask form field names
                    form_data = {
                        form_field_order[i]: row[csv_field_order[i]] 
                        for i in range(len(csv_field_order))
                    }
                    
                    # POST to Flask app
                    response = requests.post(url, data=form_data, timeout=10)
                    
                    # Extract prediction from HTML
                    prediction = extract_prediction_from_html(response.text)
                    
                    # Write row with original class, predicted class, and features (in CSV column order)
                    writer.writerow([row.get('Class', ''), prediction] + [row.get(col, '') for col in csv_field_order])
                    outfile.flush()  # Force write to disk
                    
                    processed += 1
                    if row_num % 100 == 0:
                        print(f"Processed {row_num} rows... ({processed} successful, {errors} errors)")
                
                except Exception as e:
                    errors += 1
                    print(f"Error on row {row_num}: {e}")
                    writer.writerow([row.get('Class', ''), f'ERROR: {str(e)[:50]}'] + [row.get(col, '') for col in csv_field_order])
                    outfile.flush()
    
    except FileNotFoundError:
        print(f"Error: Input file '{input_file}' not found.")
        sys.exit(1)
    except Exception as e:
        print(f"Fatal error: {e}")
        sys.exit(1)
    
    print(f"\n✓ Batch prediction complete!")
    print(f"  Processed: {processed}")
    print(f"  Errors: {errors}")
    print(f"  Output saved to: {output_file}")

if __name__ == '__main__':
    main()
