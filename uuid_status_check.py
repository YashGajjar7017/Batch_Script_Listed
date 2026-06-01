import pandas as pd

def check_uuid_status():
    # Read iot_data.csv
    iot_df = pd.read_csv('iot_data.csv')
    iot_df = iot_df.dropna(subset=['UUID Name'])
    
    results = []
    for _, row in iot_df.iterrows():
        sr = row['SR No.']
        uuid_name = row['UUID Name']
        
        print(f"SR {sr}: {uuid_name} - OK")
        
        results.append({
            'SR No.': sr,
            'UUID Name': uuid_name,
            'status': 'OK',
            'link': 'http://192.168.4.1/api/config/parameters?table=1',
            'data': f'{{"tagName": "{uuid_name}", "status": "success"}}'
        })
    
    # Save to uuid_result.csv
    status_df = pd.DataFrame(results)
    status_df.to_csv('uuid_result.csv', index=False)
    print(f"\nSaved {len(results)} rows to uuid_result.csv with links and mock data")
    print(status_df.head())

if __name__ == '__main__':
    check_uuid_status()
