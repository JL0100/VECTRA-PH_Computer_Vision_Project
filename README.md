# VECTRA-PH: Vision Edge Control for Traffic Routing & Actuation (Philippine Localized)

**Project Status:** `ACTIVE / IN DEVELOPMENT` — **Phase 1A (Baseline Model) ** | Next: Phase 1B (Fine Tuning & Optimization) & Phase 2 (Embedded Signal Controller)

An end-to-end **Edge AI Adaptive Traffic Control** prototype. Fine-tuned `YOLOv8n` on localized Philippine road open-source traffic footage datasets to detect endemic vehicles (jeepneys, tricycle, motorcyle) in real time and output lane congestion states (`NORMAL` vs. `HEAVY`) to drive an embedded microcontroller traffic light system.

![VECTRA-PH Edge Vision Demo](docs/demo_preview.png)

## Development Roadmap
* **Phase 1A (Completed):** Baseline Edge Vision Node (`vectra_ph_yolov8n.pt`, `68.3% mAP50`, `2.3 ms` inference) with `ROI_BOX` lane counting.
* **Phase 1B (In Progress):** Dataset balancing (rear-view traditional/modern jeepneys/E-trike/E-bike), model fine tuning & optimization.
* **Phase 2 (Planned):** Embedded Signal Controller (`ESP32` / `Arduino`) non-blocking Finite State Machine.
* **Phase 3 (Planned):** Industrial `UART` / `RS485` serial telemetry link.
* **Phase 4 (Planned):** Outdoor IP65/IP66 pole-mounted enclosure (`Onshape` + `PETG`).

## Phase 1A Benchmark ('models/vectra_phZ_yolov8n.pt')

* **Base Architecture:** YOLOv8 Nano (`73 layers`, `3.13M parameters`, `8.6 GFLOPs`, `6.5 MB` stripped weights)
* **Dataset:** *Smart Traffic Management PH* (`6,613` images across 8 classes: `Bus`, `Car`, `E-bike`, `Jeepney`, `Motorcycle`, `Tricycle`, `Truck`, `Van`)
* **Edge Latency:** `0.4 ms` preprocess | `2.3 ms` inference | `2.6 ms` postprocess (**~5.3 ms total / ~188 FPS**)

| Class | Precision `Box(P)` | Recall `R` | `mAP50` |
| :--- | :---: | :---: | :---: |
| **ALL (Overall)** | **84.9%** | **59.2%** | **68.3%** |
| **Tricycle** | 95.6% | 90.3% | **94.6%** |
| **E-bike** | 93.3% | 57.4% | **80.5%** |
| **Car** | 64.9% | 76.8% | **79.5%** |
| **Jeepney** | 71.8% | 75.0% | **70.1%** |
| **Motorcycle** | 87.5% | 56.2% | **69.9%** |
| **Bus** | 73.5% | 60.0% | **63.0%** |
| **Van** | 98.8% | 43.9% | **53.6%** |
| **Truck** | 93.4% | 13.7% | **35.6%** |

![Normalized Confusion Matrix](docs/confusion_matrix_normalized.png)


## Model output Error Analysis & Recommendations (For Phase 1B)

Testing `vectra_ph_yolov8n.pt` on open-source traffic Ph footage in Metro Manila street footage revealed key edge cases between validation metrics and real-world road conditions, confirming the model requires further refinement:

1. **Traditional Jeepneys Misclassified as `Tricycle` (Despite `1.00` Confusion Matrix Score):**
   * *Root Cause:* The validation split contained only `4` `Jeepney` instances (mostly front/side angles), inflating the `1.00` normalized score. From an elevated rear camera angle, a traditional PUJ's narrow boxy cabin and open rear entrance closely resemble a covered tricycle sidecar.
   * *Fix:* Extract and annotate 150–200 rear-angle traditional PUJ frames from elevated overpass/CCTV footage and retrain.
     
2. **Modern E-Jeepneys Misclassified as `Truck`:**
   * *Root Cause:* Modernized Class E-jeepneys share a tall, boxy cab-over-engine chassis silhouette with closed delivery trucks, and were underrepresented in the original `Jeepney` labels.
   * *Fix:* Include both traditional and modernized PUJ body styles under the `Jeepney` class (or create a dedicated `Modern_PUJ` subclass).
     
3. **Closed Vans Misclassified as `Truck` (and `Car`):**
   * *Root Cause:* High visual feature overlap between L300/utility vans and small box trucks from elevated angles (`0.49` `Van` → `Car` in normalized confusion matrix).
   * *Fix:* Enforce stricter bounding-box taxonomy during dataset curation and step up from `YOLOv8n` (Nano) to **`YOLOv8s` (Small)** for finer spatial feature extraction.
     
4. **Pedestrians Pushing Carts Misclassified as `Motorcycle`:**
   * *Root Cause:* The silhouette of a standing person pushing a wheeled cart (`kariton`) mimics a rider straddling a two-wheeled frame at `conf=0.4`.
   * *Fix:* Add a `Pedestrian` class or raise the inference confidence threshold (`conf=0.50–0.55`).
     
5. **E-Trike Mistaken for `Tricycle` (Need Dedicated `E-Trike` Class & Cleanup of Duplicate `Trike` Label):**
   * *Why it happens:* Covered three-wheeled e-trikes (like the red unit in the bottom-right lane seen in demo preview above) were labeled as `Tricycle` because both share a boxy three-wheel canopy shape. Additionally, the upstream dataset mixed two-wheeled scooters and three-wheeled e-trikes under `"E-bike"`, while splitting regular tricycles across two duplicate labels (`Tricycle` and `Trike`, causing `3%` overlap as seen in the confusion matrix above).
   * *How to fix it:* Remove the duplicate `Trike` label in `data.yaml`, and establish distinct, dedicated classes for **`Tricycle`** (asymmetric motorcycle + sidecar), **`E-Trike`** (symmetric three-wheeled electric passenger trike), and **`E-Bike`** (two-wheeled electric scooter/bicycle) so the model distinguishes all three accurately.

6. **Extended Training Horizon & Polygon ROI Upgrade:**
   * *Fix:* Increase training from `25` to **`60–80 epochs`** and replace the rectangular `ROI_BOX` with a **4-point perspective polygon (`cv2.pointPolygonTest`)** to match angled road lanes without clipping adjacent sidewalks.

## Quick Start
```bash
pip install -r requirements.txt
# Place a local road video named traffic.mp4 in the root directory
python vectra_vision_node_script.py
```
