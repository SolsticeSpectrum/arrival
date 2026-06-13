import cv2
import os
import tkinter as tk
import sv_ttk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageTk

def ImageAdd(*images):
    result = images[0]
    for image in images[1:]:
        result = cv2.add(result, image)
    return result

def ImageSubtract(*images):
    result = images[0]
    for image in images[1:]:
        result = cv2.subtract(result, image)
    return result
    
def ImageMultiply(*images):
    result = images[0]
    for image in images[1:]:
        result = cv2.multiply(result, image)
    return result

def ImageDifference(*images):
    result = images[0]
    for image in images[1:]:
        result = cv2.absdiff(result, image)
    return result

def ColorNegate(image):
    return cv2.bitwise_not(image)

def DisplayOutput(image):
    global output
    output = image
    result = Image.fromarray(image)
    result.thumbnail((200, 200))
    tkImg = ImageTk.PhotoImage(result)
    preview.config(image=tkImg)
    preview.image = tkImg
    
def ClearLists():
    images.clear()
    for label in labels:
        label.grid_forget()
    labels.clear()
    indices.clear()
    negates.clear()
    for checkbox in checkboxes:
        checkbox.grid_forget()
    checkboxes.clear()
    scroll.grid_remove()

def SelectImages():
    global images
    paths = filedialog.askopenfilenames(initialdir="ScriptLogoJpegs", title="Select Images", filetypes=[("JPEG files", "*.jpg")])
    
    if not paths:
        return
        
    ClearLists()
        
    imageFrame.grid(row=2, column=0, columnspan=len(operations), padx=10, pady=10, sticky="nsew")
    imageFrame.grid_rowconfigure(0, weight=1)
    negateFrame.grid(row=3, column=0, columnspan=len(operations), padx=10, pady=10, sticky="nsew")
    negateFrame.grid_rowconfigure(0, weight=1)
    
    columns = min(len(paths), 5)
    width = columns * 115
    canvas = tk.Canvas(imageFrame, width=width)
    canvas.grid(row=0, column=0, sticky="nsew")
        
    if len(paths) >= 6:
        scroll.config(command=canvas.yview)
        scroll.grid(row=0, column=1, sticky="ns")
    
    scrollable = ttk.Frame(canvas)
    canvas.create_window((0, 0), window=scrollable, anchor="nw")
    
    images = [cv2.imread(path, cv2.IMREAD_GRAYSCALE) for path in paths]
    for i, image in enumerate(paths):
        img = Image.open(image)
        img.thumbnail((100, 100))
        tkImg = ImageTk.PhotoImage(img)
        label = ttk.Label(scrollable, image=tkImg, borderwidth=2, relief="flat")
        label.image = tkImg
        label.grid(row=i // 5, column=i % 5, padx=5, pady=5, sticky="nsew")
        label.bind("<Button-1>", lambda event, idx=i: SelectImage(idx))
        labels.append(label)
        negate = tk.BooleanVar()
        checkbox = ttk.Checkbutton(negateFrame, text=f"Negate", variable=negate)
        checkbox.state(["disabled"])
        checkbox.grid(row=i // 5, column=i % 5, padx=5, pady=5, sticky="nsew")
        negates.append(negate)
        checkboxes.append(checkbox)
        
    def Configure(event):
        canvas.configure(scrollregion=canvas.bbox("all"))
    
    scrollable.bind("<Configure>", Configure)

def SelectImage(idx):
    if idx in indices:
        indices.remove(idx)
        labels[idx].config(borderwidth=2)
        labels[idx].config(relief="flat")
        checkboxes[idx].state(["disabled"])
    else:
        indices.append(idx)
        labels[idx].config(borderwidth=2)
        labels[idx].config(relief="solid")
        checkboxes[idx].state(["!disabled"])

def HandleOperation(operation):
    if len(indices) < 2:
        messagebox.showerror("Error", "Select at least two images")
        return

    negated = []
    for i, image in enumerate(images):
        if i in indices and negates[i].get():
            negated.append(ColorNegate(image))
        else:
            negated.append(image)

    imgs = [negated[i] for i in indices]

    if operation == "ImageAdd":
        result = ImageAdd(*imgs)
    elif operation == "ImageSubtract":
        result = ImageSubtract(*imgs)
    elif operation == "ImageMultiply":
        result = ImageMultiply(*imgs)
    elif operation == "ImageDifference":
        result = ImageDifference(*imgs)
    else:
        return

    if negateResult.get():
        result = ColorNegate(result)

    DisplayOutput(result)

def SaveResult():
    try:
        image = Image.fromarray(output)
        path = filedialog.asksaveasfilename(defaultextension=".jpg", filetypes=[("JPEG files", "*.jpg")])
        if path:
            image.save(path)
    except:
        messagebox.showerror("Error", "No result to save")

root = tk.Tk()
root.title("Compositor")

operations = ["ImageAdd", "ImageSubtract", "ImageMultiply", "ImageDifference"]
for i, operation in enumerate(operations):
    button = ttk.Button(root, text=operation, command=lambda operation=operation: HandleOperation(operation))
    button.grid(row=1, column=i, padx=10, pady=10)

selectButton = ttk.Button(root, text="Select Images", command=SelectImages)
selectButton.grid(row=0, column=0, columnspan=len(operations), padx=10, pady=10)

imageFrame = ttk.LabelFrame(root, text="Loaded Images")
negateFrame = ttk.LabelFrame(root, text="Negate Options")

scroll = tk.Scrollbar(imageFrame, orient="vertical")

preview = ttk.Label(root)
preview.grid(row=4, column=0, columnspan=len(operations), padx=10, pady=10)

saveButton = ttk.Button(root, text="Save Result", command=SaveResult)
saveButton.grid(row=5, column=0, columnspan=len(operations), padx=10, pady=10)

negateResult = tk.BooleanVar()
negateCheck = ttk.Checkbutton(root, text="Negate Result", variable=negateResult)
negateCheck.grid(row=6, column=0, columnspan=len(operations), padx=10, pady=10)

images = []
labels = []
indices = []
negates = []
checkboxes = []

sv_ttk.set_theme("dark")
root.mainloop()
