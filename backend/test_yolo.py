from ultralytics import YOLO

model = YOLO("yolov8x-worldv2.pt")

# Tell it exactly what food items to look for
model.set_classes([
    "apple", "banana", "orange", "carrot", "broccoli",
    "tomato", "onion", "potato", "egg", "chicken",
    "garlic", "lemon", "cucumber", "mushroom", "cheese",
    "bell pepper", "strawberry", "grapes", "watermelon", "corn"
])

results = model(r"D:\Desktop\photorecepie\test_images\apple.jpg")

for box in results[0].boxes:
    label = results[0].names[int(box.cls)]
    score = float(box.conf)
    print(f"{label}: {score:.2f}")