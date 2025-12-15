import os
import tkinter as tk
from tkinter import filedialog, ttk, messagebox
from PIL import Image, ImageTk, ImageDraw
import numpy as np

class ImageCropApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Image Cutter Tool")
        self.root.geometry("1400x900")
        
        # Переменные
        self.imageFolder = ""
        self.saveFolder = ""
        self.currentImage = None
        self.currentImagePath = None
        self.originalImage = None
        self.imageList = []
        self.currentIndex = 0
        self.tkImage = None
        self.displayImg = None
        
        # Параметры вырезания
        self.cropWidth = tk.IntVar(value=256)
        self.cropHeight = tk.IntVar(value=256)
        
        self.cropRect = None
        self.dragStart = None
        self.dragRect = None
        
        # Для отображения облости
        self.previewRect = None
        self.mousePos = None
        
        # Масштаб
        self.scaleFactor = 1.0
        self.minScale = 0.1
        self.maxScale = 5.0
        
        # Цвета
        self.rectColor = "red"
        self.previewColor = "yellow"
        self.rectWidth = 2

        self.elemSettingsList = []
        
        # Создание интерфейса
        self.createWidgets()

    def createWidgets(self):
        # Основные фреймы
        mainFrame = ttk.Frame(self.root, padding="10")
        mainFrame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        mainFrame.columnconfigure(1, weight=1)
        mainFrame.rowconfigure(3, weight=1)
        
        # Панель настроек
        settingsFrame = ttk.LabelFrame(mainFrame, text="Настройки", padding="10")
        settingsFrame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Выбор папки с изображениями
        ttk.Label(settingsFrame, text="Папка с изображениями:").grid(row=0, column=0, sticky=tk.W)
        self.sourceFolderEntry = ttk.Entry(settingsFrame, width=50)
        self.sourceFolderEntry.grid(row=0, column=1, padx=5)
        btm = ttk.Button(settingsFrame, text="Обзор...", command=self.browseSourceFolder)
        btm.grid(row=0, column=2)
        btm.config(state=tk.NORMAL)
        self.elemSettingsList.append(btm)
        
        # Выбор папки для сохранения
        ttk.Label(settingsFrame, text="Папка для сохранения:").grid(row=1, column=0, sticky=tk.W, pady=(10, 0))
        self.saveFolderEntry = ttk.Entry(settingsFrame, width=50)
        self.saveFolderEntry.grid(row=1, column=1, padx=5, pady=(10, 0))
        btm = ttk.Button(settingsFrame, text="Обзор...", command=self.browseSaveFolder)
        btm.grid(row=1, column=2, pady=(10, 0))
        btm.config(state=tk.NORMAL)
        self.elemSettingsList.append(btm)

        # Размер области вырезания - ШИРИНА
        ttk.Label(settingsFrame, text="Ширина области:").grid(row=2, column=0, sticky=tk.W, pady=(10, 0))
        widthFrame = ttk.Frame(settingsFrame)
        widthFrame.grid(row=2, column=1, sticky=tk.W, pady=(10, 0))
        
        self.widthSpinbox = ttk.Spinbox(widthFrame, from_=32, to=2048, increment=32, 
                                        textvariable=self.cropWidth, width=10, 
                                        command=self.updatePreview)
        self.widthSpinbox.pack(side=tk.LEFT)
        
        # Кнопки быстрой настройки ширины
        btm = ttk.Button(widthFrame, text="256", width=4, command=lambda: self.setSize(256, self.cropHeight.get()))
        btm.pack(side=tk.LEFT, padx=2)
        self.elemSettingsList.append(btm)
        btm = ttk.Button(widthFrame, text="512", width=4, command=lambda: self.setSize(512, self.cropHeight.get()))
        btm.pack(side=tk.LEFT, padx=2)
        self.elemSettingsList.append(btm)
        btm = ttk.Button(widthFrame, text="1024", width=4, command=lambda: self.setSize(1024, self.cropHeight.get()))
        btm.pack(side=tk.LEFT, padx=2)
        self.elemSettingsList.append(btm)
        
        # Размер области вырезания - ВЫСОТА
        ttk.Label(settingsFrame, text="Высота области:").grid(row=3, column=0, sticky=tk.W, pady=(10, 0))
        heightFrame = ttk.Frame(settingsFrame)
        heightFrame.grid(row=3, column=1, sticky=tk.W, pady=(10, 0))
        
        self.heightSpinbox = ttk.Spinbox(heightFrame, from_=32, to=2048, increment=32, 
                                         textvariable=self.cropHeight, width=10,
                                         command=self.updatePreview)
        self.heightSpinbox.pack(side=tk.LEFT)
        
        # Кнопки быстрой настройки высоты
        btm = ttk.Button(heightFrame, text="256", width=4, command=lambda: self.setSize(self.cropWidth.get(), 256))
        btm.pack(side=tk.LEFT, padx=2)
        self.elemSettingsList.append(btm)
        btm = ttk.Button(heightFrame, text="512", width=4, command=lambda: self.setSize(self.cropWidth.get(), 512))
        btm.pack(side=tk.LEFT, padx=2)
        self.elemSettingsList.append(btm)
        btm = ttk.Button(heightFrame, text="1024", width=4, command=lambda: self.setSize(self.cropWidth.get(), 1024))
        btm.pack(side=tk.LEFT, padx=2)
        self.elemSettingsList.append(btm)
        
        # Кнопка загрузки изображений
        btm = ttk.Button(settingsFrame, text="Загрузить изображения", command=self.loadImages)
        btm.grid(row=5, column=0, pady=(10, 0), padx=(20, 0))
        self.elemSettingsList.append(btm)
        
        # Кнопка отмены
        self.btmCancel = ttk.Button(settingsFrame, text="Отменить обработку", command=self.cancelProcessing, state=tk.NORMAL)
        self.btmCancel.grid(row=5, column=1, pady=(10, 0), padx=(20, 0))

        # Панель управления изображениями
        controlFrame = ttk.Frame(mainFrame)
        controlFrame.grid(row=1, column=0, columnspan=2, pady=(0, 10), sticky=(tk.W, tk.E))

        # Кнопки навигации
        self.prevBtn = ttk.Button(controlFrame, text="← Предыдущее (Left)", 
                                  command=self.prevImage, state=tk.DISABLED)
        self.prevBtn.grid(row=0, column=0, padx=5)
        
        self.nextBtn = ttk.Button(controlFrame, text="Следующее (Right)", 
                                  command=self.nextImage, state=tk.DISABLED)
        self.nextBtn.grid(row=0, column=1, padx=5)

        # Управление масштабом
        zoomFrame = ttk.Frame(controlFrame)
        zoomFrame.grid(row=0, column=4, padx=20)

        self.zoomLabel = ttk.Label(zoomFrame, text="100%")
        self.zoomLabel.pack(side=tk.LEFT, padx=5)

        # Информация об изображении
        self.imageInfo = ttk.Label(controlFrame, text="Изображение: 0/0")
        self.imageInfo.grid(row=0, column=2, padx=20)

        # Область просмотра изображения
        imageFrame = ttk.LabelFrame(mainFrame, text="Изображение", padding="10")
        imageFrame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S))
        imageFrame.columnconfigure(0, weight=1)
        imageFrame.rowconfigure(0, weight=1)

        # Холст для отображения изображения
        self.canvas = tk.Canvas(imageFrame, bg="gray", cursor="cross")
        self.canvas.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        self.canvas.bind("<MouseWheel>", self.onMousewheel)
        self.canvas.bind("<Motion>", self.onMouseMove)
        self.canvas.bind("<Button-1>", self.onMouseLeft)
        
        # Полоса прокрутки
        vScrollbar = ttk.Scrollbar(imageFrame, orient=tk.VERTICAL, command=self.canvas.yview)
        vScrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        hScrollbar = ttk.Scrollbar(imageFrame, orient=tk.HORIZONTAL, command=self.canvas.xview)
        hScrollbar.grid(row=1, column=0, sticky=(tk.W, tk.E))
        
        self.canvas.configure(yscrollcommand=vScrollbar.set, xscrollcommand=hScrollbar.set)

        # Статус бар
        self.statusBar = ttk.Label(mainFrame, text="Готово", relief=tk.SUNKEN)
        self.statusBar.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))

    def browseSourceFolder(self):
        folder = filedialog.askdirectory(title="Выберите папку с изображениями")
        if folder:
            self.sourceFolderEntry.delete(0, tk.END)
            self.sourceFolderEntry.insert(0, folder)

    def browseSaveFolder(self):
        folder = filedialog.askdirectory(title="Выберите папку для сохранения")
        if folder:
            self.saveFolderEntry.delete(0, tk.END)
            self.saveFolderEntry.insert(0, folder)

    def updatePreview(self):
        """Обновление предварительного просмотра при изменении размеров"""
        if self.mousePos:
            self.updatePreviewRect()

    def updatePreviewRect(self):
        if not self.mousePos or not self.displayImg:
            return
            
        # Удаление старого квадрата
        if self.previewRect:
            self.canvas.delete("preview")
        
        # Размер области вырезания
        displayWidth = self.cropWidth.get()
        displayHeight = self.cropHeight.get()
        
        # Получение центра квадрата
        x, y = self.mousePos
        
        # Вычисление координат прямоугольника
        x1 = x - displayWidth // 2
        y1 = y - displayHeight // 2
        x2 = x + displayWidth // 2
        y2 = y + displayHeight // 2

        if x1 < 0:
            x2 -= x1
            x1 = 0
        if x2 > self.displayImg.width:
            x1 -= x2 - self.displayImg.width
            x2 = self.displayImg.width
        if y1 < 0:
            y2 -= y1
            y1 = 0
        if y2 > self.displayImg.height:
            y1 -= y2 - self.displayImg.height
            y2 = self.displayImg.height
        
        # Ограничение координат размерами изображения
        x1 = max(0, min(x1, self.displayImg.width - 1))
        y1 = max(0, min(y1, self.displayImg.height - 1))
        x2 = max(1, min(x2, self.displayImg.width))
        y2 = max(1, min(y2, self.displayImg.height))
        
        # Рисование квадрата предварительного просмотра
        self.previewRect = self.canvas.create_rectangle(
            x1, y1, x2, y2,
            outline=self.previewColor, 
            width=2,
            dash=(5, 3),  # Пунктирная линия
            tags="preview"
        )
        
        # Фактический размер области вырезания
        sizeRexTextWidth = min(int((x2-x1) / self.scaleFactor), displayWidth)
        sizeRexTextHeight = min(int((y2-y1) / self.scaleFactor), displayHeight)

        # Отображение размеров
        if self.displayImg.width > 100 and self.displayImg.height > 100:
            self.canvas.create_text(
                x1 + 10, y1 + 15,
                text=f"{sizeRexTextWidth}x{sizeRexTextHeight}",
                fill="white",
                font=("Arial", 10, "bold"),
                anchor="nw",
                tags="preview"
            )

    def setSize(self, width, height):
        """Установка размера области"""
        self.cropWidth.set(width)
        self.cropHeight.set(height)
        self.updatePreview()

    def loadImages(self):
        self.imageFolder = self.sourceFolderEntry.get()
        self.saveFolder = self.saveFolderEntry.get()
        
        if not os.path.exists(self.imageFolder):
            messagebox.showerror("Ошибка", "Папка с изображениями не существует!")
            return
        
        if not os.path.exists(self.saveFolder):
            messagebox.showinfo("Информация", "Папка для сохранения не существует. Создаю новую...")
            os.makedirs(self.saveFolder)
        
        # Получение списка изображений
        valid_extensions = ('.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff')
        self.imageList = [
            os.path.join(self.imageFolder, f) for f in os.listdir(self.imageFolder)
            if f.lower().endswith(valid_extensions)
        ]
        
        if not self.imageList:
            messagebox.showerror("Ошибка", "В выбранной папке нет изображений!")
            return
        
        self.imageList.sort()
        self.currentIndex = 0
        
        # Загрузка первого изображения
        self.loadCurrentImage()
        
        self.statusBar.config(text=f"Загружено {len(self.imageList)} изображений")

        self.elementsSetState(state=tk.DISABLED)

        self.prevBtn.config(state=tk.DISABLED)
        if (len(self.imageList) == 1):
            self.nextBtn.config(state=tk.DISABLED)

    def loadCurrentImage(self):
        if 0 <= self.currentIndex < len(self.imageList):
            self.currentImagePath = self.imageList[self.currentIndex]
            
            try:
                # Загрузка оригинального изображения
                self.originalImage = Image.open(self.currentImagePath)
                
                # Сброс масштаба
                self.scaleFactor = 1.0
                self.zoomLabel.config(text="100%")
                
                # Отображение изображения
                self.displayImage()
                
                # Обновление информации
                self.imageInfo.config(
                    text=f"Изображение: {self.currentIndex + 1}/{len(self.imageList)} - "
                         f"{os.path.basename(self.currentImagePath)}"
                )
                
                self.statusBar.config(text=f"Загружено: {os.path.basename(self.currentImagePath)}")
                
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось загрузить изображение: {str(e)}")

        
    def elementsSetState(self, state):
        for elem in self.elemSettingsList:
            elem.config(state=state)
        self.sourceFolderEntry.config(state=state)
        self.saveFolderEntry.config(state=state)
        self.widthSpinbox.config(state=state)
        self.heightSpinbox.config(state=state)
        if state == tk.DISABLED:
            self.prevBtn.config(state=tk.NORMAL)
            self.nextBtn.config(state=tk.NORMAL)
            self.btmCancel.config(state=tk.NORMAL)
        else:
            self.prevBtn.config(state=tk.DISABLED)
            self.nextBtn.config(state=tk.DISABLED)
            self.btmCancel.config(state=tk.DISABLED)


    def cancelProcessing(self):
        self.imageFolder = ""
        self.saveFolder = ""
        self.imageList.clear()
        self.elementsSetState(state=tk.NORMAL)
        self.statusBar.config(text="Обработка прервана")
        self.currentImagePath = None
        self.originalImage = None
        self.zoomLabel.config(text="100%")
        self.imageInfo.config(text="Изображение: 0/0")
        self.displayImg = None
        self.tkImage = None
        self.canvas.delete("all")


    def prevImage(self, event=None):
        if self.imageList and self.currentIndex > 0:
            self.currentIndex -= 1
            self.loadCurrentImage()
        if (self.currentIndex == 0):
            self.prevBtn.config(state=tk.DISABLED)
        self.nextBtn.config(state=tk.NORMAL)
    
    def nextImage(self, event=None):
        if self.imageList and self.currentIndex < len(self.imageList) - 1:
            self.currentIndex += 1
            self.loadCurrentImage()
        if (self.currentIndex == len(self.imageList) - 1):
            self.nextBtn.config(state=tk.DISABLED)
        self.prevBtn.config(state=tk.NORMAL)

    def displayImage(self):
        if not self.originalImage:
            return
        
    # Удаляем предыдущее изображение, если оно существует
        if self.tkImage:
            self.tkImage = None

        # Масштабирование изображения для отображения
        displayWidth = int(self.originalImage.width * self.scaleFactor)
        displayHeight = int(self.originalImage.height * self.scaleFactor)
        
        self.displayImg = self.originalImage.resize(
            (displayWidth, displayHeight), 
            Image.Resampling.LANCZOS
        )
        
        # Конвертация для Tkinter
        self.tkImage = ImageTk.PhotoImage(self.displayImg)
        
        # Очистка холста
        self.canvas.delete("all")
        
        # Установка области прокрутки
        self.canvas.config(scrollregion=(0, 0, displayWidth, displayHeight))
        
        # Отображение изображения
        self.canvas.create_image(0, 0, anchor=tk.NW, image=self.tkImage)
        
        # Сброс прямоугольника вырезания
        self.cropRect = None
        self.dragRect = None

    def onMousewheel(self, event):
        if event.delta < 0:
            delta = -0.1
        else:
            delta = 0.1

        if event.state & 0x4:  # Ctrl нажата
            delta /= 10  # Более плавное масштабирование
            self.changeZoom(delta)
        else:
            self.changeZoom(delta)

    def onMouseMove(self, event):
        if not self.tkImage:
            return
        # Получение координат на изображении с учетом прокрутки
        x = self.canvas.canvasx(event.x)
        y = self.canvas.canvasy(event.y)
        
        # Проверка, что курсор находится на изображении
        if 0 <= x < self.displayImg.width and 0 <= y < self.displayImg.height:
            self.mousePos = (x, y)
            self.updatePreviewRect()
        else:
            self.mousePos = None
            if self.previewRect:
                self.canvas.delete("preview")
                self.preview_rect = None

    def changeZoom(self, delta):
        newScale = self.scaleFactor + delta
        newScale = max(self.minScale, min(self.maxScale, newScale))
        
        if newScale != self.scaleFactor:
            self.scaleFactor = newScale
            self.zoomLabel.config(text=f"{int(self.scaleFactor * 100)}%")
            self.displayImage()

    def onMouseLeft(self, event):
        if not self.tkImage:
            return
        # Желаемый размер области вырезания (в пикселях оригинального изображения)
        desiredDisplayWidth = self.cropWidth.get()
        desiredDisplayHeight = self.cropHeight.get()

        # Получение позиции мыши на отображаемом изображении
        display_x, display_y = self.mousePos

        display_x1 = display_x - desiredDisplayWidth // 2
        display_y1 = display_y - desiredDisplayHeight // 2
        display_x2 = display_x + desiredDisplayWidth // 2
        display_y2 = display_y + desiredDisplayHeight // 2

        # Конвертируем в оригинальные координаты
        x1 = int(display_x1 / self.scaleFactor)
        y1 = int(display_y1 / self.scaleFactor)
        x2 = int(display_x2 / self.scaleFactor)
        y2 = int(display_y2 / self.scaleFactor)

        # Ограничиваем границами
        x1 = max(0, x1)
        y1 = max(0, y1)
        x2 = min(self.originalImage.width, x2)
        y2 = min(self.originalImage.height, y2)
        # Вырезание области
        try:
            croppedImage = self.originalImage.crop((x1, y1, x2, y2))
            
            # Сохранение вырезанного изображения
            savePath = os.path.join(
                self.saveFolder, 
                f"{self.currentIndex}.png"
            )
            
            
            croppedImage.save(savePath, "PNG")
            
            # Показ сообщения об успехе
            messagebox.showinfo("Успех", f"Вырезанная область сохранена в:\n{savePath}")
            
            self.nextImage(event = None)
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить вырезанную область: {str(e)}")
def main():
    root = tk.Tk()
    app = ImageCropApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()