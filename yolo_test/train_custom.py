r"""
使用 ROD-Dataset (19 類) 微調 YOLOv8n，並針對 ESP32-S3 胸前低畫質串流加入增強設定。
用法：
  python train_custom.py --data D:\VisualAssist_Dataset\rod_19cls\data.yaml
"""

import argparse
import torch
from ultralytics import YOLO


def main():
    parser = argparse.ArgumentParser(description="微調 VisualAssist 19 類 YOLOv8n")
    parser.add_argument("--data", default=r"D:\VisualAssist_Dataset\rod_19cls\data.yaml")
    parser.add_argument("--model", default="yolov8n.pt")
    parser.add_argument("--epochs", default=50, type=int)
    parser.add_argument("--batch", default=16, type=int)
    parser.add_argument("--imgsz", default=640, type=int)
    args = parser.parse_args()

    device = "0" if torch.cuda.is_available() else "cpu"
    if device == "cpu":
        print("[WARN] 目前 PyTorch 未偵測到 CUDA，將以 CPU 訓練（速度較慢）。")
        print("       若本機有 NVIDIA GPU，建議安裝 CUDA 版 PyTorch：")
        print("       pip install torch torchvision --index-url https://download.pytorch.org/whl/cu124")

    model = YOLO(args.model)
    model.train(
        data=args.data,
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        device=device,
        weight_decay=0.0005,
        # 模擬 ESP32-S3 戶外與低照度環境變化
        hsv_h=0.015,
        hsv_s=0.6,
        hsv_v=0.4,
        degrees=5.0,
        scale=0.5,
        fliplr=0.5,
        mosaic=1.0,
        project=r"D:\VisualAssist_Dataset\runs",
        name="yolov8n_19cls",
    )


if __name__ == "__main__":
    main()
