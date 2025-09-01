import requests
import concurrent.futures
import os
from tqdm import tqdm

# --- Configuration ---
# The input file containing one URL per line.
INPUT_FILE = 'potential.txt'

# The output directory where result files will be saved.
OUTPUT_DIR = 'url_check_results'

# Number of concurrent threads to use for checking URLs.
# Adjust this based on your internet connection and system resources.
MAX_WORKERS = 20

# --- Main Script ---

def check_url(url):
    """
    Checks a single URL using a HEAD request to determine its accessibility.
    Returns the final status code and the URL.
    """
    try:
        # Using a HEAD request is faster and less intensive than GET,
        # as it doesn't download the file content.
        # allow_redirects=True will follow any 3xx redirects to the final destination.
        # timeout=10 will prevent the script from hanging on unresponsive servers.
        response = requests.head(url, allow_redirects=True, timeout=10)
        return response.status_code, url
    except requests.exceptions.RequestException as e:
        # Handle network errors, timeouts, invalid URLs, etc.
        return f"Error: {type(e).__name__}", url

def main():
    """
    Main function to read URLs, check them concurrently, and write results.
    """
    print(f"Reading URLs from '{INPUT_FILE}'...")
    try:
        with open(INPUT_FILE, 'r') as f:
            urls = [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        print(f"Error: Input file '{INPUT_FILE}' not found.")
        print("Please make sure the file exists and is in the same directory as the script.")
        return

    if not urls:
        print("Input file is empty. Nothing to check.")
        return

    # Create the output directory if it doesn't exist
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
        print(f"Created output directory: '{OUTPUT_DIR}'")

    results = {}
    print(f"Checking {len(urls)} URLs with {MAX_WORKERS} concurrent workers...")

    # Using ThreadPoolExecutor to check URLs concurrently
    with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        # Create a dictionary of future to URL
        future_to_url = {executor.submit(check_url, url): url for url in urls}

        # Use tqdm for a progress bar
        for future in tqdm(concurrent.futures.as_completed(future_to_url), total=len(urls), desc="Processing URLs"):
            try:
                status_code, url = future.result()
                if status_code not in results:
                    results[status_code] = []
                results[status_code].append(url)
            except Exception as exc:
                url = future_to_url[future]
                error_status = f"Exception: {exc}"
                if error_status not in results:
                    results[error_status] = []
                results[error_status].append(url)

    print("\n--- Summary ---")
    # Sort results by status code for cleaner output
    sorted_status_codes = sorted(results.keys(), key=lambda x: str(x))

    for status_code in sorted_status_codes:
        count = len(results[status_code])
        # Define file paths
        filename = os.path.join(OUTPUT_DIR, f'status_{str(status_code).replace(":", "")}.txt')

        print(f"Status {status_code}: Found {count} URLs. Saving to '{filename}'")

        # Write the URLs for this status code to a file
        with open(filename, 'w') as f:
            for url in sorted(results[status_code]):
                f.write(f"{url}\n")

    print("\nScript finished. Check the 'url_check_results' directory for the output files.")
    print("The most important file for your report is likely 'status_200.txt'.")

if __name__ == "__main__":
    main()
