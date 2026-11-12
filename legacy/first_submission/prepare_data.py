import pandas as pd
from sklearn.preprocessing import MinMaxScaler

# Step 1: Load our collected environmental data
df = pd.read_csv("environmental_data.csv")

# Step 2: Check the dataset
print("=== ORIGINAL DATA ===")
print(df.to_string(index=False))

print("\n=== MISSING VALUES ===")
print(df.isnull().sum())

# Step 3: Select numerical columns
numeric_columns = df.select_dtypes(include="number").columns

# Step 4: Normalize values between 0 and 1
scaler = MinMaxScaler()

normalized = pd.DataFrame(
    scaler.fit_transform(df[numeric_columns]),
    columns=numeric_columns
)

normalized.insert(0, "city", df["city"])

# Step 5: Save the normalized dataset
normalized.to_csv("normalized_data.csv", index=False)

print("\n=== NORMALIZED DATA ===")
print(normalized.to_string(index=False))

print("\nSuccess! normalized_data.csv created.")