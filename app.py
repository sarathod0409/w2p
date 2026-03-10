from flask import Flask, request, send_file, render_template_string
from pathlib import Path
import subprocess
import tempfile
import os

app = Flask(__name__)

# LibreOffice path on macOS
SOFFICE_PATH = "/Applications/LibreOffice.app/Contents/MacOS/soffice"

# Beautiful HTML page
HTML = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Word to PDF Converter</title>
    <style>
        body { font-family: 'Segoe UI', sans-serif; background: #f8f9fa; text-align: center; padding: 60px; }
        h1 { color: #1e3a8a; }
        .container { max-width: 500px; margin: 0 auto; background: white; padding: 40px; border-radius: 15px; box-shadow: 0 10px 30px rgba(0,0,0,0.1); }
        input[type="file"] { margin: 20px 0; }
        button { background: #1e40af; color: white; padding: 14px 30px; font-size: 18px; border: none; border-radius: 8px; cursor: pointer; }
        button:hover { background: #1e3a8a; }
        .status { margin-top: 20px; font-weight: bold; }
    </style>
</head>
<body>
    <div class="container">
        <h1>📄 Word to PDF Converter</h1>
        <p>Upload your .docx file and get a perfect PDF instantly (macOS)</p>
        <form method="post" enctype="multipart/form-data">
            <input type="file" name="file" accept=".docx" required>
            <br><br>
            <button type="submit">Convert to PDF</button>
        </form>
        <p class="status">{{ message }}</p>
    </div>
</body>
</html>
'''

@app.route('/', methods=['GET', 'POST'])
def upload_file():
    if request.method == 'POST':
        if 'file' not in request.files:
            return render_template_string(HTML, message="❌ No file selected")

        file = request.files['file']
        if file.filename == '' or not file.filename.lower().endswith('.docx'):
            return render_template_string(HTML, message="❌ Please upload a .docx file only")

        # Use temporary folder (no files left behind)
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_path = Path(tmp_dir)
            input_path = tmp_path / file.filename
            output_path = tmp_path / file.filename.replace('.docx', '.pdf')

            file.save(input_path)

            # Check if LibreOffice is installed
            if not Path(SOFFICE_PATH).exists():
                return render_template_string(HTML, message="❌ LibreOffice not found. Please install it from the official website.")

            try:
                # Convert using LibreOffice (headless = no window opens)
                subprocess.run([
                    SOFFICE_PATH,
                    '--headless',
                    '--convert-to', 'pdf',
                    '--outdir', str(tmp_path),
                    str(input_path)
                ], check=True, timeout=30)

                if output_path.exists():
                    return send_file(
                        output_path,
                        as_attachment=True,
                        download_name=file.filename.replace('.docx', '.pdf')
                    )
                else:
                    return render_template_string(HTML, message="❌ Conversion failed")
            except Exception as e:
                return render_template_string(HTML, message=f"❌ Error: {str(e)}")

    return render_template_string(HTML, message="")

if __name__ == '__main__':
    print("✅ Server starting... Open this link in your browser:")
    print("   http://127.0.0.1:5000")
    app.run(host='127.0.0.1', port=5000, debug=True)