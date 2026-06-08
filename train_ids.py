import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix, classification_report
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
import joblib
import os
import time

print("Starting IDS AI Training and Comparison Process...")
start_time = time.time()

# =========================
# 1. COLUMN NAMES & LOAD DATA
# =========================
columns = [
    "duration", "protocol_type", "service", "flag", "src_bytes", "dst_bytes", "land",
    "wrong_fragment", "urgent", "hot", "num_failed_logins", "logged_in", "num_compromised",
    "root_shell", "su_attempted", "num_root", "num_file_creations", "num_shells",
    "num_access_files", "num_outbound_cmds", "is_host_login", "is_guest_login", "count",
    "srv_count", "serror_rate", "srv_serror_rate", "rerror_rate", "srv_rerror_rate",
    "same_srv_rate", "diff_srv_rate", "srv_diff_host_rate", "dst_host_count",
    "dst_host_srv_count", "dst_host_same_srv_rate", "dst_host_diff_srv_rate",
    "dst_host_same_src_port_rate", "dst_host_srv_diff_host_rate", "dst_host_serror_rate",
    "dst_host_srv_serror_rate", "dst_host_rerror_rate", "dst_host_srv_rerror_rate",
    "label", "difficulty"
]

# Smart file loading - Checks both root folder and "dataset" subfolder
file_loaded = False
paths_to_check = [
    "dataset/KDDTrain+.txt", 
    "dataset/KDDTrain.parquet",
    "KDDTrain+.txt", 
    "KDDTrain.parquet"
]

for path in paths_to_check:
    if os.path.exists(path):
        print(f"Loading dataset from: {path}...")
        if path.endswith(".txt") or path.endswith(".csv"):
            df = pd.read_csv(path, names=columns)
        elif path.endswith(".parquet"):
            df = pd.read_parquet(path)
        file_loaded = True
        break

if not file_loaded:
    print("ERROR: Dataset not found. Please ensure KDDTrain files are in the 'dataset' folder.")
    exit()

print(f"Dataset loaded successfully. Total records: {df.shape[0]}")

# =========================
# 2. DYNAMICALLY CLEAN LABEL & ENCODE
# =========================
# The Kaggle parquet file uses 'class', while raw text uses 'label'. 
# This checks for the correct name dynamically.
if 'label' in df.columns:
    target_col = 'label'
elif 'class' in df.columns:
    target_col = 'class'
else:
    target_col = df.columns[-1] # Fallback to the very last column

print(f"Target column identified as: '{target_col}'")

df[target_col] = df[target_col].astype(str).str.strip()
df["binary_label"] = df[target_col].apply(lambda x: 0 if x == "normal" else 1)

print("Encoding categorical features...")
categorical_cols = ["protocol_type", "service", "flag"]
encoders = {}

for col in categorical_cols:
    if col in df.columns:
        le = LabelEncoder()
        df[col] = le.fit_transform(df[col].astype(str))
        encoders[col] = le

# =========================
# 3. PREPARE & SPLIT DATA
# =========================
# Drop the target column dynamically, along with our temporary binary label and difficulty
X = df.drop([target_col, "binary_label", "difficulty"], axis=1, errors='ignore')
y = df["binary_label"]

print("Splitting data into 80% training and 20% testing...")
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

print("Scaling numerical features...")
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# =========================
# 4. TRAIN MULTIPLE MODELS
# =========================
print("\nInitiating model training and comparison...")
models = {
    "Logistic Regression": LogisticRegression(max_iter=1000, random_state=42, n_jobs=-1),
    "Decision Tree": DecisionTreeClassifier(random_state=42),
    "Random Forest": RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1),
    "KNN": KNeighborsClassifier(n_jobs=-1),
    "SVM": SVC(probability=True, random_state=42, max_iter=2000)
}

results = {}

for name, model in models.items():
    print(f"\n-> Training {name}...")
    model_start = time.time()
    
    model.fit(X_train_scaled, y_train)
    preds = model.predict(X_test_scaled)

    acc = accuracy_score(y_test, preds)
    prec = precision_score(y_test, preds, zero_division=0)
    rec = recall_score(y_test, preds, zero_division=0)
    f1 = f1_score(y_test, preds, zero_division=0)

    # Only run CV on fast models to save time
    if name in ["Logistic Regression", "Decision Tree", "Random Forest"]:
        cv = cross_val_score(model, X_train_scaled, y_train, cv=5, n_jobs=-1).mean()
    else:
        cv = None

    results[name] = {
        "model": model,
        "accuracy": acc,
        "precision": prec,
        "recall": rec,
        "f1": f1,
        "cv_mean": cv
    }
    
    model_end = time.time()
    print(f"[{name}] Finished in {round(model_end - model_start, 2)} seconds.")
    print(f"Accuracy: {acc:.4f} | Precision: {prec:.4f} | Recall: {rec:.4f} | F1-score: {f1:.4f}")
    if cv is not None:
        print(f"CV Mean:  {cv:.4f}")

# =========================
# 5. MODEL COMPARISON
# =========================
results_df = pd.DataFrame(results).T.sort_values(by="accuracy", ascending=False)
print("\n===========================================")
print("FINAL MODEL COMPARISON (Copy for Report)")
print("===========================================")
print(results_df[["accuracy", "precision", "recall", "f1", "cv_mean"]])

best_name = results_df.index[0]
best_model = results[best_name]["model"]

print(f"\nWinning Model: {best_name}")

# =========================
# 6. FINAL EVALUATION
# =========================
final_preds = best_model.predict(X_test_scaled)
print("\nClassification Report (Best Model):")
print(classification_report(y_test, final_preds, zero_division=0))

print("Confusion Matrix:")
print(confusion_matrix(y_test, final_preds))

# =========================
# 7. SAVE ARTIFACTS
# =========================
os.makedirs("model", exist_ok=True)

joblib.dump(best_model, "model/ids_model.pkl")
joblib.dump(scaler, "model/scaler.pkl")
joblib.dump(encoders, "model/encoders.pkl")
joblib.dump(list(X.columns), "model/feature_names.pkl")

results_df.drop(columns=['model']).to_csv("model/model_comparison.csv")

print("\nProcess Complete! Artifacts saved successfully:")
print("- model/ids_model.pkl")
print("- model/scaler.pkl")
print("- model/encoders.pkl")
print("- model/feature_names.pkl")
print("- model/model_comparison.csv")
print(f"\nTotal script runtime: {round((time.time() - start_time)/60, 2)} minutes.")