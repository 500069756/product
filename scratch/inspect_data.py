import pandas as pd

FILE_PATH = r"C:\Users\bansa\OneDrive\Desktop\docs\data\processed\restaurants.parquet"

df = pd.read_parquet(FILE_PATH)
print("Columns:", df.columns.tolist())
print("\nUnique Cities:", df['City'].unique().tolist() if 'City' in df.columns else "City not found")
if 'Locality' in df.columns:
    print("\nSample Localities for each City:")
    for city in df['City'].unique()[:5]:
        localities = df[df['City'] == city]['Locality'].unique()[:5].tolist()
        print(f"{city}: {localities}")
else:
    print("\nLocality column not found")
