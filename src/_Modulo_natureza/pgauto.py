import pyautogui as pg  # Mateus: also needs OpenCV installed for confidence to work
import os

def multi_press(key, qtd):
    for i in range(qtd):
        pg.press(key)
        
def find_image(image, action, confidence=0.9):
    
    if pg.locateCenterOnScreen(image, confidence=confidence) != None:
        
        x,y = pg.locateCenterOnScreen(image, confidence=confidence)
        
        if action == 'click':
            pg.click(x=x, y=y)
        
        if action == 'move':
            pg.moveTo(x, y)
            
        if action == 'find':
            print(f'{image} encontrada')
        
        return x,y
        
    else:
        print('Imagem nao encontrada.')
        return False
