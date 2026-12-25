# ADIM 1 — Kamerayı aç, kareleri göster. Kapatmak için pencerede q'ya bas.
import cv2

KAYNAK = 0                     # kameran yoksa: "ornek/oda.mp4"

kamera = cv2.VideoCapture(KAYNAK)
if not kamera.isOpened():
    raise RuntimeError(f"Kaynak açılamadı: {KAYNAK!r}")

try:
    while True:
        tamam, kare = kamera.read()
        if not tamam:
            break
        cv2.imshow("Kamera", kare)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
finally:
    kamera.release()
    cv2.destroyAllWindows()
