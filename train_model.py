
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
import pickle
import os

# Load the dataset
data_path = 'Data/crop_recommendation.csv'
if not os.path.exists(data_path):
    print(f"Error: {data_path} not found.")
    exit(1)

df = pd.read_csv(data_path)

# Prepare features and target
# expected features based on app.py: N, P, K, temperature, humidity, ph, rainfall
features = df[['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall']]
target = df['label']

# Split data (optional, but good practice to verify)
X_train, X_test, y_train, y_test = train_test_split(features, target, test_size=0.2, random_state=42)

# Train the model
# Using parameters that generally work well for this specific dataset based on common examples
RF = RandomForestClassifier(n_estimators=20, random_state=0)
RF.fit(X_train, y_train)

# Evaluate (optional)
accuracy = RF.score(X_test, y_test)
print(f"Model trained. Accuracy on test set: {accuracy:.4f}")

# Save the model
model_dir = 'models'
os.makedirs(model_dir, exist_ok=True)
model_path = os.path.join(model_dir, 'RandomForest.pkl')

with open(model_path, 'wb') as f:
    pickle.dump(RF, f)

print(f"Model saved to {model_path}")
