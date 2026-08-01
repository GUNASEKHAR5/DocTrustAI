import cv2
import numpy as np
from ultralytics import YOLO
from app.config import settings

class VisualRedactor:
    def __init__(self):
        # Initializes YOLOv8 for detecting visual elements
        self.model = YOLO(settings.YOLO_MODEL_PATH)

    def redact_visual_elements(self, image_path: str) -> str:
        """Detects objects (e.g. faces, portraits) and overlays black bounding boxes."""
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"Unable to read image at {image_path}")

        results = self.model(image)

        for result in results:
            for box in result.boxes:
                # Obtain coordinates
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                # Overlay a solid black box over detected visual region
                cv2.rectangle(image, (x1, y1), (x2, y2), (0, 0, 0), -1)

        output_path = image_path.replace(".png", "_cv_redacted.png")
        cv2.imwrite(output_path, image)
        return output_path