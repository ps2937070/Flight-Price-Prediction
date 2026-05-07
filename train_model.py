import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
import pickle

# Load dataset
df = pd.read_csv("Flight Price Prediction.csv")

# Drop unnecessary columns
df = df.drop(["Unnamed: 0","flight","departure_time","arrival_time"], axis=1)

# One-hot encoding
df = pd.get_dummies(df, drop_first=True)

# Features & target
X = df.drop("price", axis=1)
y = df["price"]

# Save columns (IMPORTANT)
pickle.dump(X.columns, open("columns.pkl","wb"))

# Train-test split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# Train model
model = RandomForestRegressor(n_estimators=100)
model.fit(X_train, y_train)

# Save model
pickle.dump(model, open("model.pkl","wb"))

print("Model trained and saved successfully!")