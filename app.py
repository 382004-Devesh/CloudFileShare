from flask import Flask, render_template, request, redirect, url_for, send_from_directory
import os
import time

app = Flask(__name__)

UPLOAD_FOLDER = "static/uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


@app.route("/")
def home():

    files = os.listdir(app.config["UPLOAD_FOLDER"])

    file_data = []

    total_size = 0

    for file in files:

        ext = file.split(".")[-1].lower()

        if ext == "pdf":
            file_type = "PDF"
        elif ext in ["png", "jpg", "jpeg", "gif"]:
            file_type = "IMAGE"
        elif ext in ["doc", "docx"]:
            file_type = "WORD"
        elif ext in ["xls", "xlsx"]:
            file_type = "EXCEL"
        else:
            file_type = "FILE"

        file_data.append({
    "name": file,
    "type": file_type,
    "size": round(
        os.path.getsize(
            os.path.join(app.config["UPLOAD_FOLDER"], file)
        ) / (1024 * 1024),
        2
    ),
    "date": time.strftime(
        "%d-%m-%Y %H:%M",
        time.localtime(
            os.path.getmtime(
                os.path.join(app.config["UPLOAD_FOLDER"], file)
            )
        )
    )
})

        total_size += os.path.getsize(
            os.path.join(
                app.config["UPLOAD_FOLDER"],
                file
            )
        )

    storage = round(total_size / (1024 * 1024), 2)

    return render_template(
        "index.html",
        files=file_data,
        total_files=len(files),
        storage=storage
    )

@app.route("/upload", methods=["POST"])
def upload():

    file = request.files["file"]

    if file.filename != "":

        filepath = os.path.join(
            app.config["UPLOAD_FOLDER"],
            file.filename
        )

        file.save(filepath)

        os.utime(
            filepath,
            None
        )

    return redirect(url_for("home"))


@app.route("/download/<filename>")
def download(filename):

    return send_from_directory(
        app.config["UPLOAD_FOLDER"],
        filename,
        as_attachment=True
    )


@app.route("/preview/<filename>")
def preview(filename):

    return send_from_directory(
        app.config["UPLOAD_FOLDER"],
        filename
    )


@app.route("/delete/<filename>")
def delete(filename):

    path = os.path.join(
        app.config["UPLOAD_FOLDER"],
        filename
    )

    if os.path.exists(path):
        os.remove(path)

    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(debug=True)