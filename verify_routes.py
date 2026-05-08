import sys
import os

# Add project root to path
sys.path.append(os.getcwd())

from app import app

print("--- REGISTERED ROUTES ---")
for rule in app.url_map.iter_rules():
    print(f"{rule.endpoint}: {rule}")
print("-------------------------")
