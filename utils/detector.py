import cv2
import numpy as np
import os
import uuid
from flask import current_app

class PPEDetector:
    """
    YOLO-based PPE (Personal Protective Equipment) detector.

    Detects 6 types of safety equipment:
    - Safety Helmet
    - Safety Gloves
    - Safety Goggles
    - Face Mask / Respirator
    - Reflective Safety Vest
    - Safety Shoes
    """

    def __init__(self, model_dir=None):
        """
        Initialize the PPE detector with YOLO model.

        Args:
            model_dir: Directory containing YOLO model files.
                      If None, looks for 'yolo-ppe' in project structure.
        """
        if model_dir is None:
            # Look for model in project structure
            possible_paths = [
                os.path.join(os.path.dirname(__file__), '..', '..', 'yolo-ppe'),
                os.path.join('yolo-ppe'),
                'yolo_weights',
            ]
            for path in possible_paths:
                if os.path.exists(path):
                    model_dir = path
                    break

        self.model_dir = model_dir or os.path.dirname(__file__)
        self.net = None
        self.classes = []
        self.colors = []
        self.load_model()

    def load_model(self):
        """Load YOLO model and class labels."""
        # Try to load COCO names or custom PPE names
        names_path = os.path.join(self.model_dir, 'ppe.names')

        if os.path.exists(names_path):
            with open(names_path, 'r') as f:
                self.classes = [line.strip() for line in f.readlines() if line.strip()]
        else:
            # Default PPE classes if no names file
            self.classes = [
                "Safety Helmet",
                "Safety Gloves",
                "Safety Goggles",
                "Face Mask",
                "Reflective Vest",
                "Safety Shoes"
            ]

        # Generate colors for each class
        np.random.seed(42)
        self.colors = np.random.uniform(0, 255, size=(len(self.classes), 3))

        # Load YOLO weights and config
        weights_path = os.path.join(self.model_dir, 'yolov3.weights')
        config_path = os.path.join(self.model_dir, 'yolov3.cfg')

        if os.path.exists(weights_path) and os.path.exists(config_path):
            self.net = cv2.dnn.readNetFromDarknet(config_path, weights_path)
        else:
            # Placeholder: set net to None for demo mode
            print(f"⚠️  YOLO weights not found at {weights_path} or {config_path}")
            print("   Running in demo mode with placeholder detection")
            self.net = None

        # Get output layer names
        if self.net:
            layer_names = self.net.getLayerNames()
            unconnected_out_layers = self.net.getUnconnectedOutLayers().flatten()
            self.output_layers = [layer_names[i - 1] for i in unconnected_out_layers]

    def preprocess_image(self, image):
        """
        Preprocess image for YOLO input.

        Args:
            image: numpy array (BGR format from OpenCV or Flask uploaded file)

        Returns:
            blob: Preprocessed image blob for YOLE input
            original_shape: Original image dimensions (height, width)
        """
        original_shape = image.shape[:2]  # (height, width)

        # Resize to YOLO input size (416x416) maintaining aspect ratio with padding
        blob = cv2.dnn.blobFromImage(
            image,
            1/255.0,
            (416, 416),
            swapRB=True,
            crop=False
        )

        return blob, original_shape

    def detect(self, image, confidence_threshold=0.5, nms_threshold=0.4):
        """
        Detect PPE in an image.

        Args:
            image: numpy array (BGR format)
            confidence_threshold: Minimum confidence for detection (0-1)
            nms_threshold: Non-maximum suppression threshold (0-1)

        Returns:
            dict with detected PPE, missing PPE, and safety status
        """
        if self.net is None:
            # Return demo/placeholder detection
            return self._demo_detection(image)

        # Preprocess
        blob, original_shape = self.preprocess_image(image)

        # Set input to network
        self.net.setInput(blob)

        # Run forward pass
        outputs = self.net.forward(self.output_layers)

        # Process outputs
        height, width = original_shape

        # Initialize lists for detected objects
        boxes = []
        confidences = []
        class_ids = []

        for output in outputs:
            for detection in output:
                scores = detection[5:]
                confidence = np.max(scores)
                class_id = np.argmax(scores)

                if confidence > confidence_threshold:
                    # Object detected
                    center_x = int(detection[0] * width)
                    center_y = int(detection[1] * height)
                    w = int(detection[2] * width)
                    h = int(detection[3] * height)

                    # Rectangle coordinates
                    x = int(center_x - w / 2)
                    y = int(center_y - h / 2)

                    boxes.append([x, y, w, h])
                    confidences.append(float(confidence))
                    class_ids.append(class_id)

        # Apply Non-Maximum Suppression
        indices = cv2.dnn.NMSBoxes(boxes, confidences, confidence_threshold, nms_threshold)

        # Build results
        detected_ppe = []
        missing_ppe = list(self.classes)  # Start with all as "missing"

        if len(indices) > 0:
            for i in indices.flatten():
                class_id = class_ids[i]
                class_name = self.classes[class_id] if class_id < len(self.classes) else f"object_{class_id}"
                confidence = confidences[i]

                detected_ppe.append({
                    "name": class_name,
                    "confidence": round(confidence, 3),
                    "box": {
                        "x": boxes[i][0],
                        "y": boxes[i][1],
                        "w": boxes[i][2],
                        "h": boxes[i][3]
                    }
                })

                # Remove from missing list if detected
                if class_name in missing_ppe:
                    missing_ppe.remove(class_name)

        # Determine safety status
        all_required = set(self.classes)
        detected_set = set(d["name"] for d in detected_ppe)

        if not detected_set:
            safety_status = "fail"
        elif detected_set == all_required:
            safety_status = "pass"
        else:
            safety_status = "partial"

        return {
            "detected_ppe": detected_ppe,
            "missing_ppe": missing_ppe if safety_status != "pass" else [],
            "safety_status": safety_status,
            "image_shape": original_shape
        }

    def _demo_detection(self, image):
        """
        Demo mode detection - used when YOLO model isn't available.
        Returns realistic placeholder results for demonstration.
        """
        import random

        # Randomly decide detection result for demo
        # In a real demo, we'd simulate detecting some PPE items
        num_detected = random.randint(1, 4)
        detected = random.sample(self.classes, k=min(num_detected, len(self.classes)))

        missing = [item for item in self.classes if item not in detected]

        if not detected:
            safety_status = "fail"
        elif not missing:
            safety_status = "pass"
        else:
            safety_status = "partial"

        # Create dummy box data
        detected_ppe = []
        h, w = image.shape[:2]
        for i, item in enumerate(detected):
            detected_ppe.append({
                "name": item,
                "confidence": round(random.uniform(0.5, 0.95), 3),
                "box": {
                    "x": random.randint(50, w - 200),
                    "y": random.randint(50, h - 200),
                    "w": random.randint(100, 300),
                    "h": random.randint(100, 300)
                }
            })

        return {
            "detected_ppe": detected_ppe,
            "missing_ppe": missing if safety_status != "pass" else [],
            "safety_status": safety_status,
            "image_shape": image.shape[:2]
        }

    def draw_detections(self, image, detections=None, thickness=2):
        """
        Draw bounding boxes and labels on image.

        Args:
            image: numpy array (BGR format)
            detections: dict from detect() method (if None, uses internal state)
            thickness: Line thickness for boxes

        Returns:
            image with drawn detections
        """
        if self.net is None:
            # Draw in demo mode
            return self._draw_demo(image)

        if detections is None:
            return image

        detected_ppe = detections.get("detected_ppe", [])
        original_shape = detections.get("image_shape", image.shape[:2])

        h, w = original_shape

        for item in detected_ppe:
            box = item["box"]
            class_name = item["name"]
            confidence = item["confidence"]
            color = self.colors[self.classes.index(class_name) if class_name in self.classes else 0].tolist()

            # Draw bounding box
            cv2.rectangle(
                image,
                (box["x"], box["y"]),
                (box["x"] + box["w"], box["y"] + box["h"]),
                color=color,
                thickness=thickness
            )

            # Draw label background
            label = f"{class_name}: {confidence:.2f}"
            (label_w, label_h), _ = cv2.getTextSize(
                label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, thickness
            )

            cv2.rectangle(
                image,
                (box["x"], box["y"] - label_h - 10),
                (box["x"] + label_w, box["y"]),
                color=color,
                thickness=cv2.FILLED
            )

            # Draw label text
            cv2.putText(
                image,
                label,
                (box["x"], box["y"] - 5),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (255, 255, 255),
                thickness
            )

        return image

    def _draw_demo(self, image):
        """Draw demo bounding boxes without YOLO model."""
        h, w = image.shape[:2]

        # Draw 1-4 random boxes
        num_boxes = np.random.randint(1, 5)

        for _ in range(num_boxes):
            class_name = np.random.choice(self.classes)
            color = [int(c) for c in self.colors[self.classes.index(class_name)]]

            x = np.random.randint(50, w - 200)
            y = np.random.randint(50, h - 200)
            w_box = np.random.randint(100, 300)
            h_box = np.random.randint(100, 300)

            # Draw box
            cv2.rectangle(image, (x, y), (x + w_box, y + h_box), color=color, thickness=2)

            # Draw label
            label = f"{class_name}: {np.random.uniform(0.5, 0.95):.2f}"
            (label_w, label_h), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 2)

            cv2.rectangle(
                image,
                (x, y - label_h - 10),
                (x + label_w, y),
                color=color,
                thickness=cv2.FILLED
            )

            cv2.putText(
                image,
                label,
                (x, y - 5),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (255, 255, 255),
                2
            )

        return image


# Convenience function for quick detection
def detect_ppe_image(image_path, confidence=0.5, nms=0.4):
    """
    Quick function to detect PPE in an image file.

    Args:
        image_path: Path to image file
        confidence: Confidence threshold
        nms: NMS threshold

    Returns:
        Detection results dict
    """
    # Load image with OpenCV
    image = cv2.imread(image_path)
    if image is None:
        raise ValueError(f"Could not load image from {image_path}")

    detector = PPEDetector()
    results = detector.detect(image, confidence_threshold=confidence, nms_threshold=nms)

    # Draw and save result
    output_image = detector.draw_detections(image, results)
    output_path = os.path.splitext(image_path)[0] + "_output.jpg"
    cv2.imwrite(output_path, output_image)

    results["output_image_path"] = output_path
    return results