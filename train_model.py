import pandas as pd
from sklearn.linear_model import LogisticRegression
import pickle

# Create dataset
data = {
    "fever": [1,1,0,1,0,0,1,1,0,0],
    "cough": [1,0,0,1,1,0,1,0,1,0],
    "chest_pain": [1,0,0,1,0,0,1,1,0,0],
    "fatigue": [1,1,0,1,0,0,1,1,0,0],
    "breathing_difficulty": [1,0,0,1,0,0,1,1,0,0],
    "disease": ["Severe","Flu","Cold","Severe","Cold","Cold","Severe","Severe","Flu","Cold"]
}

df = pd.DataFrame(data)

X = df.drop("disease", axis=1)
y = df["disease"]

model = LogisticRegression()
model.fit(X, y)

# Save model
pickle.dump(model, open("disease_model.pkl", "wb"))

print("Model trained and saved successfully!")