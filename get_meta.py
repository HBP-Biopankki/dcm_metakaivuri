import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from tqdm import tqdm  #python -m pip --proxy http://husproxy.hus.fi:8080 install tqdm
import pydicom         # python -m pip --proxy http://husproxy.hus.fi:8080 install pydicom


#%% get all dcm files : 

def get_dcm_recursive(dirname):
    return ([os.path.join(root, f) for root, _, files in os.walk(dirname) for f in files if f.endswith(".dcm")] )

master =[]
master = get_dcm_recursive(r'O:\Data\OCT_stuff')

with open(r'O:\Data\OCT_stuff\orig_paths.txt', 'w') as outputti:
    outputti.write('\n'.join(master))

orig_files = pd.read_csv(r'O:\Data\OCT_stuff\orig_paths.txt', names = ['polku'] )

#%% Get all metadata. 

def get_metadata(row): 
    filepath = row['polku']; ac_nro = row['AC_nro']
    records = []
    data = pydicom.dcmread(filepath, stop_before_pixels=True)
    for elem in data.iterall():
        records.append({'orig_polku': filepath, 'AC_nro': ac_nro, 'tag': str(elem.tag), 'name': elem.name, 'value': str(elem.value)             })
    return records


rows = orig_files .to_dict('records')

all_records = []
MAX_WORKERS = 8  

start = time.perf_counter()
with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
    futures = {executor.submit(get_metadata, row): row for row in rows}
    for future in tqdm(as_completed(futures), total=len(futures), desc="Processing DICOMs"):
        result = future.result()
        if result:
            all_records.extend(result)

orig_master_data = pd.DataFrame(all_records)

print(f"Done! Shape: {orig_master_data.shape}")

orig_master_data.to_csv(r'O:\Data\OCT_stuff\orig_meta.csv', sep = ';', index = False)
