from simple_app import fetch_real_data_sync

# Test the data fetching function
signals = fetch_real_data_sync()
print(f"Retrieved {len(signals)} signals")
if signals:
    print("First signal:", signals[0])
else:
    print("No signals retrieved")