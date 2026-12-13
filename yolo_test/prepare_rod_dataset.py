r"""
下載並轉換 Abtinzandi/Obstacle-Detection-Dataset-YOLO (ROD-Dataset)
對應至本專案 custom_hazards.yaml 的 19 類視障街景類別。

預設將 1.47GB 資料集下載並輸出至 D:\VisualAssist_Dataset（避免佔滿 C 槽）。
用法：
  python prepare_rod_dataset.py
  python prepare_rod_dataset.py --out D:\VisualAssist_Dataset
"""

import argparse
import shutil
from pathlib import Path
from huggingface_hub import snapshot_download

# ROD-Dataset (25 類) -> custom_hazards.yaml (19 類) 映射表
# 未列入的類別（如 Building、Road）會自動過濾，避免背景框干擾避障
ROD_TO_CUSTOM = {
    3: 0,    # Person -> person
    0: 1,    # Bike -> bicycle
    2: 2,    # Car -> car
    8: 3,    # Motorcycle -> motorcycle
    16: 4,   # Bus -> bus
    15: 5,   # Truck -> truck
    4: 6,    # Stairs -> stairs
    6: 7,    # Electrical Pole -> pole
    20: 8,   # Teraffic Barrel -> bollard
    11: 9,   # Manhole -> pothole
    18: 10,  # Traffic Cone -> traffic_cone
    5: 11,   # Traffic sign -> standing_sign
    13: 12,  # Guard rail -> road_maintenance
    21: 14,  # Plant Pot -> planter
    9: 16,   # Dustbin -> trash_can
    14: 17,  # Pedestrian crosswalk -> crosswalk
}

CUSTOM_NAMES = [
    "person", "bicycle", "car", "motorcycle", "bus", "truck",
    "stairs", "pole", "bollard", "pothole", "traffic_cone",
    "standing_sign", "road_maintenance", "tree_pit", "planter",
    "streetlight", "trash_can", "crosswalk", "tactile_paving",
]


def remap_split(src_dir: Path, dst_img_dir: Path, dst_lbl_dir: Path) -> tuple[int, int]:
    src_imgs = src_dir / "images"
    src_lbls = src_dir / "labels"
    if not src_imgs.exists():
        return 0, 0

    dst_img_dir.mkdir(parents=True, exist_ok=True)
    dst_lbl_dir.mkdir(parents=True, exist_ok=True)

    kept_imgs, kept_boxes = 0, 0
    for img_path in src_imgs.rglob("*"):
        if not img_path.is_file():
            continue
        rel = img_path.relative_to(src_imgs)
        lbl_path = (src_lbls / rel).with_suffix(".txt")
        if not lbl_path.exists():
            lbl_path = src_lbls / f"{img_path.stem}.txt"
        if not lbl_path.exists():
            continue

        new_lines = []
        for line in lbl_path.read_text(encoding="utf-8").splitlines():
            parts = line.strip().split()
            if len(parts) < 5:
                continue
            old_cls = int(float(parts[0]))
            if old_cls in ROD_TO_CUSTOM:
                new_cls = ROD_TO_CUSTOM[old_cls]
                new_lines.append(f"{new_cls} {' '.join(parts[1:5])}")

        if new_lines:
            shutil.copy2(img_path, dst_img_dir / img_path.name)
            (dst_lbl_dir / lbl_path.name).write_text("\n".join(new_lines) + "\n", encoding="utf-8")
            kept_imgs += 1
            kept_boxes += len(new_lines)

    return kept_imgs, kept_boxes


def main():
    parser = argparse.ArgumentParser(description="準備 ROD-Dataset 19 類微調資料集")
    parser.add_argument("--out", default=r"D:\VisualAssist_Dataset", help="輸出根目錄")
    parser.add_argument("--raw-dir", default=None, help="已下載的原始資料集目錄（搭配 --skip-download）")
    parser.add_argument("--skip-download", action="store_true", help="跳過下載，直接轉換本地資料集")
    args = parser.parse_args()

    root = Path(args.out)
    raw_dir = Path(args.raw_dir) if args.raw_dir else (root / "raw_rod")
    out_dir = root / "rod_19cls"

    if not args.skip_download:
        print(f"[1/3] 從 Hugging Face 下載 ROD-Dataset 至 {raw_dir} (約 1.47 GB)...")
        snapshot_download(
            repo_id="Abtinzandi/Obstacle-Detection-Dataset-YOLO",
            repo_type="dataset",
            local_dir=str(raw_dir),
        )
    else:
        print(f"[1/3] 跳過下載，直接讀取本地目錄：{raw_dir}")

    print(f"[2/3] 重新映射類別至 19 類並過濾無關背景框 → {out_dir}")
    for split_src, split_dst in [("train", "train"), ("valid", "val"), ("test", "test")]:
        n_img, n_box = remap_split(
            raw_dir / split_src,
            out_dir / "images" / split_dst,
            out_dir / "labels" / split_dst,
        )
        print(f"  - {split_dst}: 保留 {n_img} 張圖片 / {n_box} 個標註框")

    print("[3/3] 產生 data.yaml...")
    names_block = "\n".join(f"  {i}: {name}" for i, name in enumerate(CUSTOM_NAMES))
    yaml_text = (
        f"path: {out_dir.resolve().as_posix()}\n"
        f"train: images/train\n"
        f"val: images/val\n"
        f"test: images/test\n\n"
        f"names:\n{names_block}\n"
    )
    (out_dir / "data.yaml").write_text(yaml_text, encoding="utf-8")
    print(f"[完成] 請使用以下設定進行訓練：{out_dir / 'data.yaml'}")


if __name__ == "__main__":
    main()
