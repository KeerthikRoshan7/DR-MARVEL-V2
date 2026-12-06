"""
Kaggle Notebook Training Script: DR-MARVEL-V2 Multi-Dataset Trainer
Combines:
  1. APTOS 2019 Blindness Detection
  2. IDRiD (Indian Diabetic Retinopathy Image Dataset)
  3. Messidor / Messidor-2

Trains CNNViTHybridLesionDetector with weighted cross-entropy + lesion burden MSE,
CosineAnnealingLR, and AMP mixed precision on Kaggle T4/P100 GPUs.
"""

import os
import glob
import pandas as pd
import numpy as np
from PIL import Image
from sklearn.model_selection import StratifiedKFold

import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
import torchvision.transforms as T

# ==============================================================================
# BLOCK 1: Multi-Dataset Harmonization (APTOS2019 + IDRiD + Messidor)
# ==============================================================================
def build_combined_dataframe(
    aptos_dir="/kaggle/input/aptos2019-blindness-detection",
    idrid_dir="/kaggle/input/idrid-dataset",
    messidor_dir="/kaggle/input/messidor2-dr-grades",
):
    records = []

    # 1. APTOS 2019
    aptos_csv = os.path.join(aptos_dir, "train.csv")
    if os.path.exists(aptos_csv):
        df = pd.read_csv(aptos_csv)
        for _, row in df.iterrows():
            img_path = os.path.join(aptos_dir, "train_images", f"{row['id_code']}.png")
            if os.path.exists(img_path):
                records.append({"image_path": img_path, "label": int(row["diagnosis"]), "source": "aptos2019"})

    # 2. IDRiD
    idrid_csvs = glob.glob(os.path.join(idrid_dir, "**", "*Training*.csv"), recursive=True)
    if idrid_csvs:
        df = pd.read_csv(idrid_csvs[0])
        img_col = [c for c in df.columns if "image" in c.lower()][0]
        lbl_col = [c for c in df.columns if "retinopathy" in c.lower() or "grade" in c.lower()][0]
        for _, row in df.iterrows():
            matches = glob.glob(os.path.join(idrid_dir, "**", f"{row[img_col]}.*"), recursive=True)
            if matches:
                records.append({"image_path": matches[0], "label": int(row[lbl_col]), "source": "idrid"})

    # 3. Messidor / Messidor-2
    mess_csvs = glob.glob(os.path.join(messidor_dir, "**", "*.csv"), recursive=True)
    if mess_csvs:
        df = pd.read_csv(mess_csvs[0])
        img_col = [c for c in df.columns if "image" in c.lower() or "id" in c.lower()][0]
        lbl_col = [c for c in df.columns if "grade" in c.lower() or "adjudicated" in c.lower() or "diagnosis" in c.lower()][0]
        for _, row in df.iterrows():
            fname = str(row[img_col])
            matches = glob.glob(os.path.join(messidor_dir, "**", f"*{fname}*"), recursive=True)
            matches = [m for m in matches if m.lower().endswith((".png", ".jpg", ".jpeg", ".tif"))]
            if matches and pd.notna(row[lbl_col]):
                records.append({"image_path": matches[0], "label": min(4, int(row[lbl_col])), "source": "messidor"})

    combined = pd.DataFrame(records)
    print(f"Combined Dataset Size: {len(combined)} images")
    if len(combined) > 0:
        print(combined["source"].value_counts())
        print(combined["label"].value_counts().sort_index())
    return combined


# ==============================================================================
# BLOCK 2: PyTorch Dataset & Augmentations
# ==============================================================================
class RetinalMultiDataset(Dataset):
    def __init__(self, df: pd.DataFrame, is_train: bool = True, img_size: int = 512):
        self.df = df.reset_index(drop=True)
        if is_train:
            self.transform = T.Compose([
                T.Resize((img_size, img_size)),
                T.RandomHorizontalFlip(p=0.5),
                T.RandomVerticalFlip(p=0.5),
                T.RandomRotation(degrees=25),
                T.ColorJitter(brightness=0.15, contrast=0.15, saturation=0.1),
                T.ToTensor(),
                T.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
            ])
        else:
            self.transform = T.Compose([
                T.Resize((img_size, img_size)),
                T.ToTensor(),
                T.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
            ])

    def __len__(self):
        return len(self.df)

    def __getitem__(self, idx):
        row = self.df.iloc[idx]
        img = Image.open(row["image_path"]).convert("RGB")
        return self.transform(img), torch.tensor(row["label"], dtype=torch.long)


# ==============================================================================
# BLOCK 3: Training Loop (Mixed Precision AMP + Class-Weighted Loss)
# ==============================================================================
def train_multidataset(model, combined_df, epochs=15, batch_size=16, lr=3e-4, save_path="best_model.pt"):
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = model.to(device)

    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    train_idx, val_idx = next(skf.split(combined_df, combined_df["label"]))
    train_ds = RetinalMultiDataset(combined_df.iloc[train_idx], is_train=True)
    val_ds = RetinalMultiDataset(combined_df.iloc[val_idx], is_train=False)

    train_loader = DataLoader(train_ds, batch_size=batch_size, shuffle=True, num_workers=2, pin_memory=True)
    val_loader = DataLoader(val_ds, batch_size=batch_size, shuffle=False, num_workers=2, pin_memory=True)

    # Inverse-frequency class weights for imbalanced DR grades
    counts = combined_df.iloc[train_idx]["label"].value_counts().sort_index().values
    weights = torch.tensor(1.0 / (counts + 1e-6), dtype=torch.float32)
    weights = (weights / weights.sum() * 5.0).to(device)

    criterion = nn.CrossEntropyLoss(weight=weights)
    optimizer = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-4)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=epochs)
    scaler = torch.cuda.amp.GradScaler(enabled=torch.cuda.is_available())

    best_acc = 0.0
    for epoch in range(1, epochs + 1):
        model.train()
        train_loss = 0.0
        for imgs, labels in train_loader:
            imgs, labels = imgs.to(device), labels.to(device)
            optimizer.zero_grad()
            with torch.cuda.amp.autocast(enabled=torch.cuda.is_available()):
                out = model(imgs)
                loss = criterion(out["severity_logits"], labels)
            scaler.scale(loss).backward()
            scaler.step(optimizer)
            scaler.update()
            train_loss += loss.item() * imgs.size(0)

        scheduler.step()
        model.eval()
        correct, total = 0, 0
        with torch.no_grad():
            for imgs, labels in val_loader:
                imgs, labels = imgs.to(device), labels.to(device)
                out = model(imgs)
                preds = out["severity_logits"].argmax(dim=1)
                correct += (preds == labels).sum().item()
                total += labels.size(0)

        val_acc = correct / max(1, total)
        print(f"Epoch {epoch:02d}/{epochs} | Train Loss: {train_loss / len(train_ds):.4f} | Val Acc: {val_acc:.4f}")
        if val_acc > best_acc:
            best_acc = val_acc
            torch.save({"model_state_dict": model.state_dict(), "val_acc": best_acc}, save_path)
            print(f"  ✓ Saved new best checkpoint ({best_acc:.4f}) -> {save_path}")

    return best_acc
