# Configuration for CIOS code scanning

import os

def get_incremental_files(last_scan_time):
    """Get list of files changed since last scan"""
    current_time = os.path.getmtime('cios/code_scan/cache')
    if current_time > last_scan_time:
        return [f for f in os.listdir('cios/code/') if os.path.isfile(os.path.join('cios/code/', f))]
    else:
        return []

def set_last_scan_time():
    """Set the time of the last scan to the current time"""
    with open('cios/code_scan/cache', 'w') as f:
        f.write(str(os.path.getmtime('cios/code_scan/cache')))

def run_code_scan(files):
    """Run code scan on given files"""
    for file in files:
        print(f"Scanning {file}...")
        # Add actual code scanning logic here

if __name__ == "__main__":
    last_scan_time = 0
    if os.path.exists('cios/code_scan/cache'):
        last_scan_time = float(open('cios/code_scan/cache').read())
    files_to_scan = get_incremental_files(last_scan_time)
    run_code_scan(files_to_scan)
    set_last_scan_time()
