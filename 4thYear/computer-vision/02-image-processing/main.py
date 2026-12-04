import cv2
import numpy as np
import matplotlib.pyplot as plt

imagem = cv2.imread("foto2.jpeg")

cinza = cv2.cvtColor(imagem, cv2.COLOR_BGR2GRAY)

cinza_suave = cv2.medianBlur(cinza, 5)

bordas = cv2.Canny(cinza_suave, 100, 200)

bordas_dilatadas = cv2.dilate(bordas, None, iterations=1)

mascara = cv2.bitwise_not(bordas_dilatadas)

cor_suave = cv2.bilateralFilter(imagem, d=9, sigmaColor=200, sigmaSpace=200)

cartoon = cv2.bitwise_and(cor_suave, cor_suave, mask=mascara)

cartoon_rgb = cv2.cvtColor(cartoon, cv2.COLOR_BGR2RGB)

plt.imshow(cartoon_rgb)
plt.axis('off')
plt.show()


