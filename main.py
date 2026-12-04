# Pierwsza wersja projektu - najprostezy kod ktory tylko rozpoznaje twarze na zdjeciu i printuje ich liczbe

import cv2 as cv

detector = cv.FaceDetectorYN.create(
    model="face_detection_yunet_2026may.onnx",
    config="",
    input_size=(320, 320),
    score_threshold=0.9,
    nms_threshold=0.3,
    top_k=5000
)

cap = cv.VideoCapture(0)
_, photo = cap.read()
detector.setInputSize((photo.shape[1], photo.shape[0]))


while True:
    _, photo = cap.read()
    _, faces = detector.detect(photo)

    if faces is not None:
        print(f"Liczba twarzy: {len(faces)}")

        for face in faces:
            box = list(map(int, face[:4]))
            x, y, w, h = box
            confidence = face[14]

            cv.rectangle(photo, (x, y), (x + w, y + h), (0, 255, 0), 3)

            label = f"{confidence:.2f}"
            cv.putText(photo, label, (x, y - 10),  cv.FONT_HERSHEY_SCRIPT_SIMPLEX, 1, (0, 255, 0), 2)

    else:
        print("brak twarzy w klatce")

    cv.imshow("Obraz", photo)
    if cv.waitKey(1) & 0xFF == ord('q'):
        break

cv.destroyAllWindows()