import requests
import csv
import os
from datetime import datetime, timedelta
import pytz
import json

# ===== Channel Info =====
CHANNELS = [
    {"node": "Node-1", "id": "3025977", "api_key": "0ZU5WXQ1KRSHD17V"},
    {"node": "Node-2", "id": "3025981", "api_key": "GEHIMRWDP0PHS3FF"},
    {"node": "Node-3", "id": "3025984", "api_key": "0C80WL3KOH8LEJ12"},
    {"node": "Node-4", "id": "3025986", "api_key": "FCZW1JNSHKSTGSKF"},
    {"node": "Node-5", "id": "3025987", "api_key": "KKBYTGQHYKFXYMLW"},
    {"node": "Node-6", "id": "3025988", "api_key": "2IVA2ABJQT63J099"},
    {"node": "Node-7", "id": "3025989", "api_key": "0UFJBXDFDI5HWU71"},
    {"node": "Node-8", "id": "3025990", "api_key": "MFZ1EQUWIASVZOMY"}
]

RESULTS_LIMIT = 8000
SAVE_FOLDER = "/Users/likhithkanigolla/IIITH/code-files/Kiet_calibration/Nodes_data"  # Windows fixed path

# ===== Field Name Mapping =====
FIELD_MAP = {
    "field1": "pm2.5",
    "field2": "pm10",
    "field3": "temp",
    "field4": "humidity",
    "field5": "noise"
}

# ===== Create folder to store CSV files =====
os.makedirs(SAVE_FOLDER, exist_ok=True)

# ===== Timezone Configuration =====
INDIA_TZ = pytz.timezone('Asia/Kolkata')  # GMT +5:30
UTC_TZ = pytz.UTC

def fetch_channel_data(channel_id, api_key, results=RESULTS_LIMIT):
    """
    Fetch data from a ThingSpeak channel
    """
    url = f"https://api.thingspeak.com/channels/{channel_id}/feeds.json"
    params = {
        'api_key': api_key,
        'results': results
    }
    
    try:
        print(f"Fetching data for channel {channel_id}...")
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()
        return data
    except requests.exceptions.RequestException as e:
        print(f"Error fetching data for channel {channel_id}: {e}")
        return None

def convert_to_india_time(utc_timestamp):
    """
    Convert UTC timestamp to India timezone (GMT +5:30)
    """
    try:
        # Parse the UTC timestamp from ThingSpeak
        utc_dt = datetime.strptime(utc_timestamp, '%Y-%m-%dT%H:%M:%SZ')
        utc_dt = UTC_TZ.localize(utc_dt)
        
        # Convert to India timezone
        india_dt = utc_dt.astimezone(INDIA_TZ)
        return india_dt.strftime('%Y-%m-%d %H:%M:%S')
    except Exception as e:
        print(f"Error converting timestamp {utc_timestamp}: {e}")
        return utc_timestamp

def save_to_csv(channel_data, node_name):
    """
    Save channel data to CSV file with India timezone
    """
    if not channel_data or 'feeds' not in channel_data:
        print(f"No data available for {node_name}")
        return
    
    feeds = channel_data['feeds']
    if not feeds:
        print(f"No feeds available for {node_name}")
        return
    
    # Create CSV filename
    filename = f"{node_name}_data.csv"
    filepath = os.path.join(SAVE_FOLDER, filename)
    
    # Write CSV file
    with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['timestamp_india', 'timestamp_utc'] + list(FIELD_MAP.values())
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        
        # Write header
        writer.writeheader()
        
        # Write data
        for feed in feeds:
            row = {
                'timestamp_india': convert_to_india_time(feed['created_at']),
                'timestamp_utc': feed['created_at']
            }
            
            # Add sensor data
            for field_key, field_name in FIELD_MAP.items():
                value = feed.get(field_key, '')
                # Convert to float if possible, otherwise keep as string
                try:
                    row[field_name] = float(value) if value else ''
                except (ValueError, TypeError):
                    row[field_name] = value if value else ''
            
            writer.writerow(row)
    
    print(f"Data saved to {filepath} ({len(feeds)} records)")

def fetch_all_channels():
    """
    Fetch data from all configured channels
    """
    print("Starting data fetch from ThingSpeak channels...")
    print(f"Timezone: GMT +5:30 (Asia/Kolkata)")
    print(f"Results limit: {RESULTS_LIMIT}")
    print("-" * 50)
    
    for channel in CHANNELS:
        print(f"\nProcessing {channel['node']}...")
        
        # Fetch data
        data = fetch_channel_data(channel['id'], channel['api_key'])
        
        if data:
            # Save to CSV
            save_to_csv(data, channel['node'])
        else:
            print(f"Failed to fetch data for {channel['node']}")
    
    print("\n" + "=" * 50)
    print("Data fetch completed!")
    print(f"CSV files saved in: {SAVE_FOLDER}")

def main():
    """
    Main function to execute the data fetching process
    """
    try:
        fetch_all_channels()
    except KeyboardInterrupt:
        print("\nProcess interrupted by user")
    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    main()