# Głowny kod programu który implementuje rozpoznwanie twarzy a nastepnie przetworzenie tych informacji  na kat glowy i publikacji
# ich na wezle ros2 jazzy który moze byc odbierany przez gazebo

import os
import math

import cv2 as cv
import numpy as np
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64


class FaceDetector(Node):
    def __init__(self):
        super().__init__('face_detector')

        model_src = os.path.join(os.path.dirname(os.path.realpath(__file__)),'face_detection_yunet_2026may.onnx')
        self.pub = self.create_publisher(Float64, '/rotator/cmd_pos', 10)

        self.detector = cv.FaceDetectorYN.create(
            model=model_src,
            config="",
            input_size=(320, 320),
            score_threshold=0.9,
            nms_threshold=0.3,
            top_k=5000
        )

        self.cap = cv.VideoCapture(0)
        _, photo = self.cap.read()
        self.detector.setInputSize((photo.shape[1], photo.shape[0]))

        self.neutral = 0.0 # pozycja srodka nosa ustawiana przez nacisniecie c
        self.target = 0.0
        self.last_ratio = None

    # Liczymy jak nos przesunal sie wzgledem oczu + normalizujemy to przez odleglosc miedzy oczami
    def oblicz_skret_nosa(self, face):
        prawe_oko_x = face[4]
        lewe_oko_x = face[6]
        nos_x = face[8]

        srodek_oczu = (prawe_oko_x + lewe_oko_x) / 2.0
        odleglosc_oczu = abs(lewe_oko_x - prawe_oko_x)

        if odleglosc_oczu < 1: # dzielenie przez 0
            return None
        return (nos_x - srodek_oczu) / odleglosc_oczu

    def znajdz_najwieksza_twarz(self, faces):
        najwieksza_twarz = faces[0]
        najwieksze_pole = 0

        for face in faces:
            szerokosc = face[2]
            wysokosc = face[3]
            pole = szerokosc * wysokosc

            if pole > najwieksze_pole:
                najwieksze_pole = pole
                najwieksza_twarz = face

        return najwieksza_twarz

    def run(self):
        while rclpy.ok():
            ok, photo = self.cap.read()
            if not ok:
                continue
            _, faces = self.detector.detect(photo)

            if faces is not None:
                print(f"liczba twarzy: {len(faces)}")

                # obrazek na kamerke
                for face in faces:
                    x = int(face[0])
                    y = int(face[1])
                    w = int(face[2])
                    h = int(face[3])
                    pewnosc = face[14]
                    cv.rectangle(photo, (x, y), (x + w, y + h), (0, 255, 0))
                    cv.putText(photo, f"{pewnosc:.2f}", (x, y - 10),cv.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0))

                    punkty_x = [face[4], face[6], face[8], face[10], face[12]]
                    punkty_y = [face[5], face[7], face[9], face[11], face[13]]

                    for i in range(5):
                        px = int(punkty_x[i])
                        py = int(punkty_y[i])
                        cv.circle(photo, (px, py), 3, (0, 0, 255), -1)


                glowna_twarz = self.znajdz_najwieksza_twarz(faces)
                ratio = self.oblicz_skret_nosa(glowna_twarz)

                if ratio is not None:
                    self.last_ratio = ratio

                    scale = 1.5 # wzmocnienie ruchu
                    sign = 1.0 # zmiana obrotu w prawo/lewo
                    output = sign * scale * (ratio - self.neutral)

                    if output > 1.4: output = 1.4
                    elif output < -1.4: output = -1.4

                    self.target = output

                    # Kat dla usera
                    kat_stopnie = int(math.degrees(self.target))
                    cv.putText(photo, f"{kat_stopnie}", (10, 30), cv.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0))
            else:
                print("brak twarzy")

            self.pub.publish(Float64(data=float(self.target)))

            cv.imshow("Obraz", photo)
            key = cv.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            # Naciśniecie c powoduje centrowanie obrotu glowy (center)
            if key == ord('c') and self.last_ratio is not None:
                self.neutral = self.last_ratio
                self.target = 0.0

        self.cap.release()
        cv.destroyAllWindows()


def main():
    rclpy.init()
    node = FaceDetector()
    try:
        node.run()
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.try_shutdown()

if __name__ == '__main__':
    main()