from flask import Flask, request, render_template, url_for
import os
from PIL import Image, ImageDraw
import pytesseract

app = Flask(__name__)

# Path to Tesseract executable
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

UPLOAD_FOLDER = 'static/uploads'
MASKED_FOLDER = 'static/masked'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(MASKED_FOLDER, exist_ok=True)

@app.route('/', methods=['GET', 'POST'])
def upload_file():
    if request.method == 'POST':
        file = request.files['file']
        if file and file.filename:
            filename = file.filename

            # Save original file
            upload_path = os.path.join(UPLOAD_FOLDER, filename)
            file.save(upload_path)

            # Masked file path
            masked_filename = 'masked_' + filename
            masked_path = os.path.join(MASKED_FOLDER, masked_filename)

            # Perform masking
            mask_image(upload_path, masked_path)

            return render_template('results.html',
                                   original_url=url_for('static', filename='uploads/' + filename),
                                   masked_url=url_for('static', filename='masked/' + masked_filename))
    return render_template('index.html')

def mask_image(input_path, output_path):
    image = Image.open(input_path)
    draw = ImageDraw.Draw(image)

    # Perform OCR to get word boxes
    ocr_data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)

    # Loop through all words and draw a black rectangle over them
    n_boxes = len(ocr_data['text'])
    for i in range(n_boxes):
        text = ocr_data['text'][i].strip()
        if text:  # Only mask non-empty text
            (x, y, w, h) = (ocr_data['left'][i], ocr_data['top'][i],
                           ocr_data['width'][i], ocr_data['height'][i])
            draw.rectangle([(x, y), (x + w, y + h)], fill='black')

    image.save(output_path)

if __name__ == '__main__':
    app.run(debug=True)
